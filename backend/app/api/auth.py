from __future__ import annotations

import re

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select

from app.api.deps import DB, CurrentUser
from app.models import User
from app.services.security import hash_password, make_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Credentials(BaseModel):
    email: str = Field(max_length=200)
    password: str = Field(min_length=8, max_length=128)
    name: str | None = Field(None, max_length=120)

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL.match(v):
            raise ValueError("Некорректный e-mail")
        return v


class UserOut(BaseModel):
    id: int
    email: str
    name: str | None


class AuthOut(BaseModel):
    token: str
    user: UserOut


@router.post("/register", response_model=AuthOut, status_code=201)
def register(body: Credentials, db: DB):
    if db.scalar(select(User).where(User.email == body.email)):
        raise HTTPException(409, "Этот e-mail уже зарегистрирован")
    user = User(email=body.email, name=(body.name or "").strip() or None, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    return AuthOut(token=make_token(user.id), user=UserOut.model_validate(user, from_attributes=True))


@router.post("/login", response_model=AuthOut)
def login(body: Credentials, db: DB):
    user = db.scalar(select(User).where(User.email == body.email))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Неверный e-mail или пароль")
    return AuthOut(token=make_token(user.id), user=UserOut.model_validate(user, from_attributes=True))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user
