import os
import subprocess
import sys
from pathlib import Path

import pytest
from flask import Flask

REPO_ROOT = Path(__file__).resolve().parent.parent


def register(client, email="ana@example.com", password="s3cret-pass", name="Ana"):
    return client.post("/register", data={"name": name, "email": email, "password": password})


def login(client, email="ana@example.com", password="s3cret-pass"):
    return client.post("/login", data={"email": email, "password": password})


def start_app_with_env(secret_value):
    """Import app.py in a fresh interpreter with the given SECRET_KEY environment."""
    env = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
    env["DATABASE_URL"] = "sqlite:///:memory:"
    if secret_value is not None:
        env["SECRET_KEY"] = secret_value
    return subprocess.run(
        [sys.executable, "-c", "import app"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )


def test_app_uses_secret_key_from_environment(app):
    assert app.config["SECRET_KEY"] == "test-only-secret-key-not-for-production"


def test_app_refuses_to_start_when_secret_key_is_missing():
    result = start_app_with_env(None)

    assert result.returncode != 0
    assert "SECRET_KEY environment variable is missing or empty" in result.stderr


@pytest.mark.parametrize("value", ["", "   "])
def test_app_refuses_to_start_when_secret_key_is_empty(value):
    result = start_app_with_env(value)

    assert result.returncode != 0
    assert "SECRET_KEY environment variable is missing or empty" in result.stderr


def test_hardcoded_legacy_secret_is_not_accepted(app, client):
    # Sessions signed with the old hardcoded key must be rejected.
    forger = Flask("forger")
    forger.config["SECRET_KEY"] = "finance_secret"
    cookie = forger.session_interface.get_signing_serializer(forger).dumps({"user_id": 1})
    client.set_cookie("session", cookie)

    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_session_signed_with_wrong_key_is_rejected(app, client):
    forger = Flask("forger")
    forger.config["SECRET_KEY"] = "attacker-chosen-key"
    cookie = forger.session_interface.get_signing_serializer(forger).dumps({"user_id": 1})
    client.set_cookie("session", cookie)

    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_login_session_is_accepted_by_protected_pages(app, client):
    register(client)
    login(client)

    response = client.get("/dashboard")

    assert response.status_code == 200


def test_logout_ends_the_session(app, client):
    register(client)
    login(client)
    client.get("/logout")

    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
