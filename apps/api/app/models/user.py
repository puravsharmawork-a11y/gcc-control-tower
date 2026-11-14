"""ORM model - User."""
from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, enum_values


class UserRole(str, enum.Enum):
    gcc_leader = "gcc_leader"
    function_head = "function_head"
    hq_stakeholder = "hq_stakeholder"
    admin = "admin"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", values_callable=enum_values),
        nullable=False,
        default=UserRole.hq_stakeholder,
    )
    function_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("gcc_functions.id", name="fk_users_function_id"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Eager-loaded so async code never triggers a lazy load.
    function: Mapped["GCCFunction | None"] = relationship(  # noqa: F821
        "GCCFunction", foreign_keys=[function_id], lazy="joined"
    )
