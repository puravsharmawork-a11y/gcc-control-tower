"""ORM models - Metric and EarlyWarning."""
from __future__ import annotations

import enum
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, JSONType, TimestampMixin, enum_values


class WarningSeverity(str, enum.Enum):
    info = "info"
    warning = "warning"
    critical = "critical"


class Metric(Base, TimestampMixin):
    __tablename__ = "metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    function_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("gcc_functions.id"), nullable=True
    )
    current_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    previous_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    target_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    trend_direction: Mapped[str | None] = mapped_column(String(10), nullable=True)
    trend_pct: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    sparkline_data: Mapped[Any | None] = mapped_column(JSONType, nullable=True)
    source_system: Mapped[str | None] = mapped_column(String(100), nullable=True)
    data_owner: Mapped[str | None] = mapped_column(String(255), nullable=True)
    certified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    last_certified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    as_of_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class EarlyWarning(Base, CreatedAtMixin):
    __tablename__ = "early_warnings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[WarningSeverity] = mapped_column(
        Enum(WarningSeverity, name="warning_severity", values_callable=enum_values),
        nullable=False,
        default=WarningSeverity.info,
    )
    function_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("gcc_functions.id"), nullable=True
    )
    metric_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    acknowledged_by: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True
    )
    acknowledged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
