"""ORM model - DataPipeline."""
from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, enum_values


class PipelineStatus(str, enum.Enum):
    fresh = "fresh"
    stale = "stale"
    failed = "failed"
    running = "running"


class DataPipeline(Base, TimestampMixin):
    __tablename__ = "data_pipelines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    function_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("gcc_functions.id"), nullable=True
    )
    source_system: Mapped[str | None] = mapped_column(String(100), nullable=True)
    destination: Mapped[str | None] = mapped_column(String(100), nullable=True)
    schedule_cron: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[PipelineStatus] = mapped_column(
        Enum(PipelineStatus, name="pipeline_status", values_callable=enum_values),
        nullable=False,
        default=PipelineStatus.fresh,
    )
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_success_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    rows_processed: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    sla_hours: Mapped[Decimal | None] = mapped_column(Numeric(5, 1), nullable=True)
    is_critical: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
