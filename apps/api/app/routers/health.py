"""Health check router."""
from __future__ import annotations

import time
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "gcc-control-tower-api",
        "version": "1.0.0",
    }


@router.get("/health/detailed")
async def health_detailed() -> dict:
    checks: dict[str, dict] = {}

    # --- Database check ---
    db_status = "ok"
    db_latency = None
    try:
        from app.core.database import engine
        t0 = time.monotonic()
        async with engine.connect() as conn:
            from sqlalchemy import text
            await conn.execute(text("SELECT 1"))
        db_latency = round((time.monotonic() - t0) * 1000, 2)
    except Exception as exc:
        db_status = f"error: {exc}"
    checks["database"] = {"status": db_status, "latency_ms": db_latency}

    # --- Redis check ---
    redis_status = "ok"
    redis_latency = None
    try:
        from app.core.cache import get_redis
        t0 = time.monotonic()
        r = get_redis()
        await r.ping()
        redis_latency = round((time.monotonic() - t0) * 1000, 2)
    except Exception as exc:
        redis_status = f"unavailable: {exc}"
    checks["redis"] = {"status": redis_status, "latency_ms": redis_latency}

    overall = "healthy" if all(c["status"] == "ok" for c in checks.values()) else "degraded"
    return {
        "status": overall,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "gcc-control-tower-api",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "checks": checks,
    }
