"""Auth router - login against the users table, JWT issuance and current-user lookup."""
from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import create_access_token, decode_access_token, verify_password
from app.models import User
from app.models.base import utcnow

logger = logging.getLogger(__name__)

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    name: str


class UserRead(BaseModel):
    email: str
    name: str
    role: str
    function_name: str | None = None


def _unauthorized(detail: str = "Could not validate credentials") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def _find_user(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(func.lower(User.email) == email.strip().lower()))
    return result.scalar_one_or_none()


def _to_user_read(user: User) -> UserRead:
    return UserRead(
        email=user.email,
        name=user.full_name,
        role=user.role.value,
        function_name=user.function.name if user.function else None,
    )


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserRead:
    """Validate the bearer token and load the (still active) user from the database."""
    try:
        payload = decode_access_token(token)
    except ValueError:
        raise _unauthorized() from None

    email = payload.get("sub")
    if not email:
        raise _unauthorized()

    user = await _find_user(db, email)
    if user is None or not user.is_active:
        raise _unauthorized()
    return _to_user_read(user)


@router.post("/token", response_model=Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await _find_user(db, form_data.username)
    # Always run a bcrypt verification (even for unknown users) to keep timing uniform.
    password_ok = verify_password(form_data.password, user.hashed_password if user else None)
    if user is None or not password_ok or not user.is_active:
        raise _unauthorized("Incorrect email or password")

    user.last_login = utcnow()
    access_token = create_access_token(user.email, {"role": user.role.value})
    logger.info("Login: %s (%s)", user.email, user.role.value)
    return Token(
        access_token=access_token,
        token_type="bearer",
        role=user.role.value,
        name=user.full_name,
    )


@router.get("/me", response_model=UserRead)
async def get_me(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return current_user
