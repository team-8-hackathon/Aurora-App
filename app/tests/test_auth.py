import subprocess
import sys
import os

import pytest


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
