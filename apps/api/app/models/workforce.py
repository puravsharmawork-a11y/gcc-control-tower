"""ORM models - GCCFunction and HeadcountSnapshot."""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, TimestampMixin


class GCCFunction(Base, TimestampMixin):
    __tablename__ = "gcc_functions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # users.function_id <-> gcc_functions.head_user_id is a circular reference,
    # so one side is created with ALTER TABLE (use_alter) after both tables exist.
    head_user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", name="fk_functions_head_user", use_alter=True),
        nullable=True,
    )
    cost_center: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class HeadcountSnapshot(Base, CreatedAtMixin):
    __tablename__ = "headcount_snapshots"
    __table_args__ = (
        UniqueConstraint("function_id", "snapshot_date", name="uq_headcount_function_date"),
        Index("ix_headcount_function_date", "function_id", "snapshot_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    function_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("gcc_functions.id"), nullable=False
    )
    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
    headcount: Mapped[int] = mapped_column(Integer, nullable=False)
    open_roles: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    attrition_ytd: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    avg_tenure_months: Mapped[Decimal | None] = mapped_column(Numeric(6, 1), nullable=True)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
