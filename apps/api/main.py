"""GCC Control Tower API – application entry point."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from sqlalchemy import text

from app.core.cache import close_redis
from app.core.config import settings
from app.core.database import engine
from app.routers import (
    ai,
    auth,
    close,
    export,
    health,
    metrics,
    pipelines,
    recon,
    workforce,
)

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:  # noqa: ARG001
    """Check the database on startup; release connections on shutdown.

    The schema is created ONLY by Alembic (``alembic upgrade head``) - the app never
    calls ``create_all`` - so what runs in production is exactly what was migrated.
    Demo data is loaded separately with ``python -m app.services.seed_service``.
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            has_users = await conn.scalar(text("SELECT to_regclass('public.users')::text"))
        if has_users is None:
            logger.warning("Database is reachable but empty - run: alembic upgrade head")
        else:
            logger.info("Database connection OK.")
    except Exception as exc:  # noqa: BLE001
        logger.error("Database is NOT reachable (%s). Logins will fail until it is up.", exc)

    yield

    await close_redis()
    await engine.dispose()
    logger.info("Connections closed.")


def create_application() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description="Production API for GCC Control Tower Dashboard",
        version="1.0.0",
        default_response_class=ORJSONResponse,
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    # ── Routers ───────────────────────────────────────────────────────────────
    app.include_router(health.router, tags=["Health"])
    app.include_router(auth.router, prefix="/auth", tags=["Auth"])
    app.include_router(metrics.router, prefix="/metrics", tags=["Metrics"])
    app.include_router(close.router, prefix="/close", tags=["Close"])
    app.include_router(recon.router, prefix="/recon", tags=["Reconciliation"])
    app.include_router(pipelines.router, prefix="/pipelines", tags=["Pipelines"])
    app.include_router(workforce.router, prefix="/workforce", tags=["Workforce"])
    app.include_router(ai.router, prefix="/ai", tags=["AI"])
    app.include_router(export.router, prefix="/export", tags=["Export"])

    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
        log_level=settings.LOG_LEVEL.lower(),
    )
