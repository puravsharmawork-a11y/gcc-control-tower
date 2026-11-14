"""Redis cache client with async support.  Every call degrades gracefully if Redis is down."""
from __future__ import annotations

import json
import logging
from typing import Any

import redis.asyncio as aioredis

from app.core.config import settings

logger = logging.getLogger(__name__)

_redis: aioredis.Redis | None = None


def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
    return _redis


async def close_redis() -> None:
    global _redis
    if _redis is not None:
        await _redis.aclose()
        _redis = None


async def cache_get(key: str) -> Any | None:
    try:
        raw = await get_redis().get(key)
        return None if raw is None else json.loads(raw)
    except Exception as exc:  # noqa: BLE001 - cache must never break a request
        logger.warning("Redis GET failed for %s: %s", key, exc)
        return None


async def cache_set(key: str, value: Any, ttl: int | None = None) -> None:
    try:
        await get_redis().setex(
            key, ttl or settings.CACHE_TTL_SECONDS, json.dumps(value, default=str)
        )
    except Exception as exc:  # noqa: BLE001
        logger.warning("Redis SET failed for %s: %s", key, exc)


async def cache_delete(pattern: str) -> None:
    """Delete keys matching a glob pattern (SCAN, not KEYS, so it never blocks Redis)."""
    try:
        client = get_redis()
        keys = [key async for key in client.scan_iter(match=pattern, count=200)]
        if keys:
            await client.delete(*keys)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Redis DELETE failed for %s: %s", pattern, exc)
