"""Shared FastAPI dependencies."""
from __future__ import annotations

import hmac
from typing import Annotated

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.session import get_db
from app.models import User
from app.services.security import read_token

DB = Annotated[Session, Depends(get_db)]


def optional_user(db: DB, authorization: Annotated[str | None, Header()] = None) -> User | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    uid = read_token(authorization[7:])
    return db.get(User, uid) if uid else None


def current_user(user: Annotated[User | None, Depends(optional_user)]) -> User:
    if user is None:
        raise HTTPException(401, "Требуется вход в аккаунт")
    return user


def admin(x_admin_token: Annotated[str | None, Header()] = None) -> None:
    expected = get_settings().admin_token
    if not expected or not x_admin_token or not hmac.compare_digest(x_admin_token, expected):
        raise HTTPException(403, "Admin API disabled or wrong token")


CurrentUser = Annotated[User, Depends(current_user)]
