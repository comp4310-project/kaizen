"""NFR1: logging out ends the token on the server, and wrong passwords are limited."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select

from kaizen.api.auth import LOCKOUT, MAX_FAILED_LOGINS
from kaizen.db import ActivityLog, AuthToken
from tests.conftest import PASSWORD, login


def wrong(client, username: str = "analyst"):
    return client.post("/auth/login", json={"username": username, "password": "not-the-password"})


def right(client, username: str = "analyst"):
    return client.post("/auth/login", json={"username": username, "password": PASSWORD})


def actions(app) -> list[str]:
    with app.state.sessionmaker() as session:
        return [row.action for row in session.scalars(select(ActivityLog).order_by(ActivityLog.id))]


def age_log(app, by: timedelta) -> None:
    """Moves every activity log row back in time, as if `by` had passed."""
    with app.state.sessionmaker() as session:
        for row in session.scalars(select(ActivityLog)):
            row.created_at = row.created_at - by
        session.commit()


def test_logout_ends_the_token(app, client) -> None:
    headers = login(client, "analyst")
    assert client.get("/me", headers=headers).status_code == 200
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/me", headers=headers).status_code == 401
    with app.state.sessionmaker() as session:
        assert session.scalars(select(AuthToken)).all() == []
    assert actions(app) == ["login", "logout"]


def test_logout_only_ends_its_own_token(client) -> None:
    phone, laptop = login(client, "analyst"), login(client, "analyst")
    client.post("/auth/logout", headers=phone)
    assert client.get("/me", headers=laptop).status_code == 200


def test_logout_needs_a_valid_token(client) -> None:
    assert client.post("/auth/logout").status_code == 401
    assert client.post("/auth/logout", headers={"Authorization": "Bearer made-up"}).status_code == 401


def test_logout_refuses_an_expired_token(app, client) -> None:
    headers = login(client, "analyst")
    with app.state.sessionmaker() as session:
        for token in session.scalars(select(AuthToken)):
            token.expires_at = token.expires_at - timedelta(hours=13)
        session.commit()
    assert client.post("/auth/logout", headers=headers).status_code == 401


def test_too_many_wrong_passwords_lock_the_account(app, client) -> None:
    for _ in range(MAX_FAILED_LOGINS):
        assert wrong(client).status_code == 401
    locked = right(client)
    assert locked.status_code == 429
    assert "15 minutes" in locked.json()["detail"]
    # Other accounts are not affected.
    assert right(client, "admin").status_code == 200
    assert actions(app) == ["login_failed"] * MAX_FAILED_LOGINS + ["login_locked", "login"]


def test_the_lock_ends_after_the_lockout(app, client) -> None:
    for _ in range(MAX_FAILED_LOGINS):
        wrong(client)
    assert right(client).status_code == 429
    age_log(app, LOCKOUT + timedelta(seconds=1))
    assert right(client).status_code == 200


def test_tries_while_locked_do_not_extend_it(app, client) -> None:
    for _ in range(MAX_FAILED_LOGINS):
        wrong(client)
    age_log(app, LOCKOUT - timedelta(minutes=1))
    for _ in range(3):
        assert wrong(client).status_code == 429
    age_log(app, timedelta(minutes=1, seconds=1))
    assert right(client).status_code == 200


def test_a_correct_login_resets_the_count(client) -> None:
    for _ in range(MAX_FAILED_LOGINS - 1):
        wrong(client)
    assert right(client).status_code == 200
    for _ in range(MAX_FAILED_LOGINS - 1):
        assert wrong(client).status_code == 401
    assert right(client).status_code == 200


def test_unknown_usernames_are_never_locked(client) -> None:
    for _ in range(MAX_FAILED_LOGINS + 2):
        assert wrong(client, "nobody").status_code == 401
