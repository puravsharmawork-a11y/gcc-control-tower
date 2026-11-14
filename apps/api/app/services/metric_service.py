"""
metric_service.py — Metric retrieval & cache layer for GCC Control Tower.

Fetches metrics from PostgreSQL and caches responses in Redis (5-min TTL).
Falls back to in-memory mock data when DB is unavailable (pilot mode).
"""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

CACHE_TTL = 300  # 5 minutes


async def get_metrics(
    db: AsyncSession,
    cache: Any,                       # aioredis client or None
    category: str | None = None,
    function_id: int | None = None,
) -> list[dict[str, Any]]:
    """
    Return metrics list.  Uses Redis cache when available.
    """
    cache_key = f"metrics:{category or 'all'}:{function_id or 'all'}"

    # Try cache
    if cache is not None:
        try:
            cached = await cache.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as exc:
            logger.warning("Redis get failed: %s", exc)

    # Query DB
    try:
        rows = await _fetch_from_db(db, category, function_id)
        result = [_row_to_dict(r) for r in rows]
    except Exception as exc:
        logger.error("DB metric fetch failed: %s — using mock fallback", exc)
        result = _mock_metrics(category)

    # Store in cache
    if cache is not None:
        try:
            await cache.setex(cache_key, CACHE_TTL, json.dumps(result, default=str))
        except Exception as exc:
            logger.warning("Redis set failed: %s", exc)

    return result


async def _fetch_from_db(
    db: AsyncSession,
    category: str | None,
    function_id: int | None,
) -> list[Any]:
    from app.models.metric import Metric
    stmt = select(Metric)
    if category:
        stmt = stmt.where(Metric.category == category)
    if function_id:
        stmt = stmt.where(Metric.function_id == function_id)
    result = await db.execute(stmt)
    return result.scalars().all()


def _row_to_dict(row: Any) -> dict[str, Any]:
    return {
        "code": row.code,
        "name": row.name,
        "category": row.category,
        "current_value": float(row.current_value) if row.current_value is not None else None,
        "previous_value": float(row.previous_value) if row.previous_value is not None else None,
        "target_value": float(row.target_value) if row.target_value is not None else None,
        "unit": row.unit,
        "trend_direction": row.trend_direction,
        "trend_pct": float(row.trend_pct) if row.trend_pct is not None else None,
        "sparkline_data": row.sparkline_data or [],
        "trust": {
            "source": row.source_system or "Illustrative data · Pilot",
            "owner": row.data_owner or "GCC Finance",
            "certified": row.certified,
            "last_updated": row.as_of_date.isoformat() if row.as_of_date else "2026-11-13",
        },
    }


def _mock_metrics(category: str | None) -> list[dict[str, Any]]:
    """In-memory fallback when DB is unreachable."""
    all_metrics = [
        {
            "code": "headcount_total",
            "name": "Total Headcount",
            "category": "Workforce",
            "current_value": 847,
            "previous_value": 831,
            "target_value": 900,
            "unit": "people",
            "trend_direction": "up",
            "trend_pct": 1.92,
            "sparkline_data": [782, 795, 801, 810, 816, 820, 822, 827, 831, 833, 835, 840, 847],
            "trust": {
                "source": "Workday (HCM) · Illustrative data · Pilot",
                "owner": "HRBP GCC",
                "certified": True,
                "last_updated": "2026-11-13",
            },
        },
        {
            "code": "open_roles",
            "name": "Open Roles",
            "category": "Workforce",
            "current_value": 53,
            "previous_value": 61,
            "target_value": 30,
            "unit": "roles",
            "trend_direction": "down",
            "trend_pct": -13.11,
            "sparkline_data": [78, 74, 70, 68, 65, 63, 61, 60, 59, 57, 56, 54, 53],
            "trust": {
                "source": "Workday (Recruiting) · Illustrative data · Pilot",
                "owner": "Talent Acquisition",
                "certified": True,
                "last_updated": "2026-11-13",
            },
        },
        {
            "code": "close_progress",
            "name": "Nov-26 Close Progress",
            "category": "Close",
            "current_value": 67,
            "previous_value": 54,
            "target_value": 100,
            "unit": "%",
            "trend_direction": "up",
            "trend_pct": 24.07,
            "sparkline_data": [0, 15, 28, 42, 54, 60, 67],
            "trust": {
                "source": "Close Management System · Illustrative data · Pilot",
                "owner": "Corporate Accounting",
                "certified": True,
                "last_updated": "2026-11-13",
            },
        },
        {
            "code": "recon_exceptions_open",
            "name": "Open Recon Exceptions",
            "category": "Close",
            "current_value": 18,
            "previous_value": 23,
            "target_value": 0,
            "unit": "items",
            "trend_direction": "down",
            "trend_pct": -21.74,
            "sparkline_data": [31, 29, 27, 26, 25, 24, 23, 22, 21, 20, 19, 19, 18],
            "trust": {
                "source": "Reconciliation Engine · Illustrative data · Pilot",
                "owner": "Revenue Accounting",
                "certified": False,
                "last_updated": "2026-11-13",
            },
        },
        {
            "code": "pipeline_health",
            "name": "Pipeline Health",
            "category": "Data Platform",
            "current_value": 75,
            "previous_value": 83,
            "target_value": 98,
            "unit": "%",
            "trend_direction": "down",
            "trend_pct": -9.64,
            "sparkline_data": [98, 97, 95, 92, 90, 88, 85, 84, 83, 81, 79, 77, 75],
            "trust": {
                "source": "Dagster Orchestration · Illustrative data · Pilot",
                "owner": "Data Engineering",
                "certified": True,
                "last_updated": "2026-11-13",
            },
        },
        {
            "code": "attrition_ytd",
            "name": "Attrition YTD",
            "category": "Workforce",
            "current_value": 8.4,
            "previous_value": 9.2,
            "target_value": 7.0,
            "unit": "%",
            "trend_direction": "down",
            "trend_pct": -8.70,
            "sparkline_data": [11.2, 10.8, 10.4, 10.1, 9.8, 9.5, 9.3, 9.2, 9.0, 8.8, 8.7, 8.5, 8.4],
            "trust": {
                "source": "Workday (HCM) · Illustrative data · Pilot",
                "owner": "HRBP GCC",
                "certified": True,
                "last_updated": "2026-11-13",
            },
        },
    ]
    if category:
        return [m for m in all_metrics if m["category"] == category]
    return all_metrics
