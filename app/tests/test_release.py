import pytest
from sqlalchemy import inspect, text

from app.models import Admin, Blog, SplashParagraph, Testimonial, Topic, db
from app.release import schema_state

MODELS = [Admin, Topic, Blog, Testimonial, SplashParagraph]


@pytest.fixture
def seed_env(monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "owner")
    monkeypatch.setenv("ADMIN_PASSWORD", "first-pass")


def seed(runner):
    r = runner.invoke(args=["release", "seed"])
    assert r.exit_code == 0, r.output


def counts():
    return {m.__tablename__: m.query.count() for m in MODELS}


def test_schema_state_current(app_ctx):
    assert schema_state() == "current"


def test_schema_state_behind(set_revision):
    set_revision("762826f5a6cb")
    assert schema_state() == "behind"


def test_schema_state_behind_when_never_migrated(set_revision):
    set_revision(None)
    assert schema_state() == "behind"


def test_schema_state_ahead(set_revision):
    set_revision("ffffffffffff")
    assert schema_state() == "ahead"


def test_migrate_accepts_newer_database(runner, set_revision):
    set_revision("ffffffffffff")
    r = runner.invoke(args=["release", "migrate"])
    assert r.exit_code == 0, r.output
    assert schema_state() == "ahead"


def test_migrate_upgrades_older_database(runner, set_revision):
    set_revision("762826f5a6cb")
    r = runner.invoke(args=["release", "migrate"])
    assert r.exit_code == 0, r.output
    assert schema_state() == "current"


def test_founder_bio_column_is_wide_enough():
    columns = {c["name"]: c for c in inspect(db.engine).get_columns("splashparagraphs")}
    assert columns["paragraph"]["type"].length == 1000


def test_seed_twice_changes_nothing(runner, seed_env):
    seed(runner)
    first = counts()
    seed(runner)
    assert first == counts() == {
        "admins": 1,
        "topics": 4,
        "blogs": 48,
        "testimonials": 5,
        "splashparagraphs": 8,
    }


def test_seed_does_not_restore_deleted_content(runner, seed_env):
    seed(runner)
    Testimonial.query.delete()
    db.session.commit()
    seed(runner)
    assert Testimonial.query.count() == 0


def test_seed_does_not_restore_a_site_that_was_emptied(runner, seed_env):
    seed(runner)
    for model in (Blog, Topic, Testimonial, SplashParagraph):
        model.query.delete()
    db.session.commit()
    seed(runner)
    assert counts() == {**dict.fromkeys(counts(), 0), "admins": 1}


def test_seed_keeps_changed_admin_password(runner, seed_env):
    seed(runner)
    Admin.query.one().password = "changed"
    db.session.commit()
    seed(runner)
    assert Admin.query.one().check_password("changed")


def test_seed_requires_admin_password(runner, monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "owner")
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    r = runner.invoke(args=["release", "seed"])
    assert r.exit_code != 0
    assert "ADMIN_PASSWORD" in r.output
    assert counts()["topics"] == 0


def test_long_testimonial_is_rejected(client):
    data = {"first_name": "A", "last_name": "B", "stars": 5, "body": "x" * 1001}
    r = client.post("/api/testimonial/new", data=data)
    assert r.status_code == 401
    assert "errors" in r.json
