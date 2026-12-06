"""Passwords, login tokens and role checks (NFR1)."""

from __future__ import annotations

import hashlib
import math
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from kaizen.db import ActivityLog, AuthToken, Role, User, utcnow

TOKEN_LIFETIME = timedelta(hours=12)
# After this many wrong passwords for one account inside LOCKOUT, logins to it are refused
# until the oldest of them is LOCKOUT old. A correct login resets the count.
MAX_FAILED_LOGINS = 5
LOCKOUT = timedelta(minutes=15)
_bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_token(session: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    session.add(AuthToken(token_hash=_hash_token(token), user_id=user.id, expires_at=utcnow() + TOKEN_LIFETIME))
    return token


def get_session(request: Request):
    session = request.app.state.sessionmaker()
    try:
        yield session
    finally:
        session.close()


def _aware(moment: datetime) -> datetime:
    # SQLite gives datetimes back without a time zone; they were stored as UTC.
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def current_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    session: Session = Depends(get_session),
) -> AuthToken:
    """The stored token behind this request, if it is known, unexpired and its user active."""
    unauthorised = HTTPException(status.HTTP_401_UNAUTHORIZED, "log in first", {"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise unauthorised
    row = session.scalar(select(AuthToken).where(AuthToken.token_hash == _hash_token(credentials.credentials)))
    if row is None or _aware(row.expires_at) < datetime.now(timezone.utc):
        raise unauthorised
    user = session.get(User, row.user_id)
    if user is None or not user.active:
        raise unauthorised
    return row


def current_user(token: AuthToken = Depends(current_token), session: Session = Depends(get_session)) -> User:
    return session.get(User, token.user_id)


def lockout_minutes(session: Session, user: User) -> int:
    """Minutes until `user` may try to log in again, or 0 if they may now.

    Counts wrong passwords in the last LOCKOUT since the user's last successful login.
    Attempts refused while locked are logged as `login_locked` and do not count, so
    someone guessing cannot keep the real user locked out for longer than LOCKOUT.
    """
    now = datetime.now(timezone.utc)
    since = now - LOCKOUT
    last_login = session.scalar(
        select(func.max(ActivityLog.created_at)).where(ActivityLog.user_id == user.id, ActivityLog.action == "login")
    )
    if last_login is not None:
        since = max(since, _aware(last_login))
    failures = list(
        session.scalars(
            select(ActivityLog.created_at)
            .where(ActivityLog.user_id == user.id, ActivityLog.action == "login_failed", ActivityLog.created_at > since)
            .order_by(ActivityLog.created_at)
        )
    )
    if len(failures) < MAX_FAILED_LOGINS:
        return 0
    # The lock ends when the earliest of the last MAX_FAILED_LOGINS failures leaves the window.
    ends = _aware(failures[-MAX_FAILED_LOGINS]) + LOCKOUT
    return max(1, math.ceil((ends - now).total_seconds() / 60))


def require(*roles: Role):
    def check(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "your role cannot do this")
        return user

    return check


def unit_scope(user: User, unit: str | None) -> str | None:
    """The unit filter a request may use. Managers only get their own unit (NFR1).

    A manager who asks for another unit gets 403, and one who asks for none gets their own.
    Everyone else gets the unit they asked for, upper-cased, or None for all units.
    """
    if user.role is Role.MANAGER:
        if unit and unit.upper() != user.unit:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "managers can only view their own unit")
        return user.unit
    return unit.upper() if unit else None
