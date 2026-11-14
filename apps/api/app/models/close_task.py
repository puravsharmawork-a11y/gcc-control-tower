"""ORM models - CloseStage and CloseTask."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class CloseStage(Base, TimestampMixin):
    __tablename__ = "close_stages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    period: Mapped[str] = mapped_column(String(20), nullable=False)  # e.g. "2026-11"
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    planned_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    planned_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    actual_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    actual_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    completion_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="not_started")
    tasks_total: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    tasks_complete: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    at_risk_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    tasks: Mapped[list["CloseTask"]] = relationship(back_populates="stage")


class CloseTask(Base, TimestampMixin):
    __tablename__ = "close_tasks"
    __table_args__ = (
        Index("ix_close_tasks_stage", "stage_id"),
        Index("ix_close_tasks_function", "function_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stage_id: Mapped[int] = mapped_column(Integer, ForeignKey("close_stages.id"), nullable=False)
    function_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("gcc_functions.id"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    owner: Mapped[str | None] = mapped_column(String(255), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="not_started")
    is_at_risk: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    blocker_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    stage: Mapped["CloseStage"] = relationship(back_populates="tasks")
