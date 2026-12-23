import subprocess
import sys
import os

import pytest

from app.models import Admin, db


def test_login_succeeds(client, admin):
    r = client.post("/api/auth/login", data={"username": "tester", "password": "test-pass"})
    assert r.status_code == 200
    assert r.json["username"] == "tester"


def test_login_wrong_password(client, admin):
    r = client.post("/api/auth/login", data={"username": "tester", "password": "nope"})
    assert r.status_code == 401


@pytest.mark.parametrize("name", ["SECRET_KEY", "DATABASE_URL"])
def test_startup_fails_without_setting(name):
    env = {**os.environ, name: ""}
    r = subprocess.run(
        [sys.executable, "-c", "import app"], env=env, capture_output=True, text=True
    )
    assert r.returncode != 0
    assert f"{name} is not set" in r.stderr


def test_rejected_password_change_explains_why(admin_client):
    r = admin_client.put("/api/auth/update-password", json={"password": ""})
    assert r.status_code == 401
    assert r.json["errors"]


def test_rejected_new_admin_explains_why(admin_client):
    r = admin_client.post("/api/auth/add-admin", json={"username": "", "password": ""})
    assert r.status_code == 401
    assert r.json["errors"]


def test_delete_admin_that_does_not_exist(admin_client):
    r = admin_client.delete("/api/auth/999/delete_admin")
    assert r.status_code == 404
    assert r.json == {"errors": ["Admin account not found"]}


def test_delete_someone_elses_account(admin_client):
    other = Admin(username="other", password="test-pass")
    db.session.add(other)
    db.session.commit()
    r = admin_client.delete(f"/api/auth/{other.id}/delete_admin")
    assert r.status_code == 403
    assert r.json == {"errors": ["Not your account"]}


def test_delete_own_account(admin_client, admin):
    r = admin_client.delete(f"/api/auth/{admin.id}/delete_admin")
    assert r.status_code == 200
    assert Admin.query.count() == 0
