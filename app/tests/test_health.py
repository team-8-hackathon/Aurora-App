import time

import pytest

from app import app
from app.models import db


@pytest.fixture
def broken_db(monkeypatch):
    """Point the app at an address that never answers."""
    from sqlalchemy import create_engine

    engine = create_engine(
        "postgresql://aurora:aurora@10.255.255.1/aurora",
        connect_args={"connect_timeout": 3},
    )
    monkeypatch.setitem(db._app_engines[app], None, engine)


@pytest.fixture
def force_https(monkeypatch):
    monkeypatch.setitem(app.config, "FORCE_HTTPS", True)


HTTP = {"X-Forwarded-Proto": "http"}


def test_healthz_without_database(client, broken_db):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json == {"status": "ok"}


def test_readyz_ready(client):
    r = client.get("/readyz")
    assert r.status_code == 200
    assert r.json == {"status": "ready"}


def test_readyz_when_database_is_newer(client, set_revision):
    set_revision("ffffffffffff")
    assert client.get("/readyz").status_code == 200


def test_readyz_when_database_is_older(client, set_revision):
    set_revision("762826f5a6cb")
    r = client.get("/readyz")
    assert r.status_code == 503
    assert r.json == {"status": "not ready", "reason": "schema"}


def test_readyz_database_down(client, broken_db):
    start = time.monotonic()
    r = client.get("/readyz")
    assert time.monotonic() - start < 5
    assert r.status_code == 503
    assert r.json == {"status": "not ready", "reason": "database"}


def test_unknown_api_path_is_404(client):
    assert client.get("/api/nope").status_code == 404


def test_unknown_page_returns_react_app(client, tmp_path, monkeypatch):
    (tmp_path / "index.html").write_text("<title>Aurora</title>")
    monkeypatch.setattr(app, "static_folder", str(tmp_path))
    r = client.get("/articles/42")
    assert r.status_code == 200
    assert b"Aurora" in r.data


def test_no_https_redirect_by_default(client):
    assert client.get("/healthz", headers=HTTP).status_code == 200
    assert client.get("/api/topics/", headers=HTTP).status_code == 200


def test_https_redirect_when_enabled(client, force_https):
    r = client.get("/api/topics/", headers=HTTP)
    assert r.status_code == 301
    assert r.location.startswith("https://")
    assert client.get("/healthz", headers=HTTP).status_code == 200
    assert client.get("/readyz", headers=HTTP).status_code == 200


def test_health_checks_set_no_cookies():
    r = app.test_client().get("/healthz")
    assert "Set-Cookie" not in r.headers


def test_readyz_when_database_freezes(client, freezable_db):
    assert client.get("/readyz").status_code == 200
    freezable_db.clear()
    for _ in range(2):  # the second check must not queue behind the first
        start = time.monotonic()
        r = client.get("/readyz")
        assert time.monotonic() - start < 5
        assert r.status_code == 503
        assert r.json["reason"] == "database"
    freezable_db.set()
    deadline = time.monotonic() + 5
    while client.get("/readyz").status_code != 200:
        assert time.monotonic() < deadline, "never recovered"
        time.sleep(0.1)


def test_missing_static_file_is_404(client):
    assert client.get("/static/js/main.old.js").status_code == 404
