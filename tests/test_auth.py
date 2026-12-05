import pytest
from werkzeug.security import check_password_hash

from models import db, User


def register(client, email="ana@example.com", password="s3cret-pass", name="Ana"):
    return client.post("/register", data={"name": name, "email": email, "password": password})


def login(client, email="ana@example.com", password="s3cret-pass"):
    return client.post("/login", data={"email": email, "password": password})


def insert_legacy_user(email, plain_password):
    """Create a row the way the original code did: password stored as plain text."""
    db.session.add(User(name="Legacy", email=email, password=plain_password))
    db.session.commit()


def test_registration_creates_user_and_redirects_to_login(app, client):
    response = register(client)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    assert User.query.filter_by(email="ana@example.com").count() == 1


def test_registered_password_is_stored_as_hash_not_plain_text(app, client):
    register(client, password="s3cret-pass")

    user = User.query.filter_by(email="ana@example.com").one()

    assert user.password != "s3cret-pass"
    assert user.password.startswith(("scrypt:", "pbkdf2:"))
    assert check_password_hash(user.password, "s3cret-pass")


def test_successful_login_redirects_to_dashboard_and_sets_session(app, client):
    register(client)

    response = login(client)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")
    with client.session_transaction() as sess:
        assert sess["user_id"] == User.query.filter_by(email="ana@example.com").one().id


def test_incorrect_password_is_rejected(app, client):
    register(client, password="s3cret-pass")

    response = login(client, password="wrong-pass")

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data
    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_unknown_email_gets_the_same_rejection_message(app, client):
    response = login(client, email="nobody@example.com")

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data


def test_legacy_plain_text_password_still_logs_in_and_is_upgraded(app, client):
    insert_legacy_user("old@example.com", "legacy-pass")

    response = login(client, email="old@example.com", password="legacy-pass")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")
    user = User.query.filter_by(email="old@example.com").one()
    assert user.password != "legacy-pass"
    assert check_password_hash(user.password, "legacy-pass")


def test_legacy_record_with_wrong_password_is_rejected_and_left_unchanged(app, client):
    insert_legacy_user("old@example.com", "legacy-pass")

    response = login(client, email="old@example.com", password="guess")

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data
    user = User.query.filter_by(email="old@example.com").one()
    assert user.password == "legacy-pass"


def test_upgraded_account_logs_in_with_the_same_password_afterwards(app, client):
    insert_legacy_user("old@example.com", "legacy-pass")
    login(client, email="old@example.com", password="legacy-pass")
    client.get("/logout")

    response = login(client, email="old@example.com", password="legacy-pass")

    assert response.status_code == 302


def test_registering_an_existing_email_does_not_overwrite_the_stored_password(app, client):
    register(client, password="original-pass")
    original_hash = User.query.filter_by(email="ana@example.com").one().password

    response = register(client, password="attacker-pass")

    assert response.status_code == 200
    assert b"Email already registered" in response.data
    assert User.query.filter_by(email="ana@example.com").one().password == original_hash


def test_malformed_stored_hash_does_not_crash_login(app, client):
    db.session.add(User(name="Broken", email="bad@example.com", password="scrypt:not-a-valid-hash"))
    db.session.commit()

    response = login(client, email="bad@example.com", password="anything")

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data
