import os

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql://aurora:aurora@localhost:5434/aurora_test"
)
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["SECRET_KEY"] = "test-only"

import pytest
from flask_migrate import upgrade
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app import app as flask_app
from app.models import Admin, db

if not make_url(TEST_DATABASE_URL).database.endswith("_test"):
    raise RuntimeError("Tests wipe the database, so its name must end in _test")


@pytest.fixture(scope="session", autouse=True)
def schema():
    with flask_app.app_context():
        with db.engine.begin() as conn:
            conn.execute(text("DROP SCHEMA public CASCADE"))
            conn.execute(text("CREATE SCHEMA public"))
        upgrade()


@pytest.fixture(autouse=True)
def app_ctx(schema):
    with flask_app.app_context():
        yield
        db.session.remove()
        tables = ", ".join(t.name for t in db.metadata.sorted_tables)
        with db.engine.begin() as conn:
            conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture
def runner():
    return flask_app.test_cli_runner()


@pytest.fixture
def client():
    client = flask_app.test_client()
    client.get("/api/auth/")  # sets the CSRF cookie the forms need
    return client


@pytest.fixture
def admin():
    admin = Admin(username="tester", password="test-pass")
    db.session.add(admin)
    db.session.commit()
    return admin


@pytest.fixture
def admin_client(client, admin):
    r = client.post(
        "/api/auth/login", data={"username": "tester", "password": "test-pass"}
    )
    assert r.status_code == 200
    return client


@pytest.fixture
def set_revision(app_ctx):
    """Pretend the database is at another migration. None means never migrated."""

    def write(revision):
        with db.engine.begin() as conn:
            conn.execute(text("DELETE FROM alembic_version"))
            if revision:
                conn.execute(
                    text("INSERT INTO alembic_version VALUES (:r)"), {"r": revision}
                )

    with db.engine.connect() as conn:
        original = conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
    yield write
    write(original)


@pytest.fixture
def freezable_db(app_ctx, monkeypatch):
    """Route the app through a proxy that can stop passing data, like a hung server."""
    import socket
    import threading
    from sqlalchemy import create_engine

    target = make_url(TEST_DATABASE_URL)
    running = threading.Event()
    running.set()
    listener = socket.create_server(("127.0.0.1", 0))
    sockets = [listener]

    def pump(source, sink):
        try:
            while data := source.recv(65536):
                running.wait()
                sink.sendall(data)
        except OSError:
            pass

    def accept():
        while True:
            try:
                inbound, _ = listener.accept()
                outbound = socket.create_connection((target.host, target.port or 5432))
            except OSError:
                return
            sockets.extend([inbound, outbound])
            for pair in [(inbound, outbound), (outbound, inbound)]:
                threading.Thread(target=pump, args=pair, daemon=True).start()

    threading.Thread(target=accept, daemon=True).start()
    engine = create_engine(
        target.set(host="127.0.0.1", port=listener.getsockname()[1]),
        **flask_app.config["SQLALCHEMY_ENGINE_OPTIONS"],
    )
    monkeypatch.setitem(db._app_engines[flask_app], None, engine)
    yield running
    running.set()
    engine.dispose()
    for s in sockets:
        s.close()
