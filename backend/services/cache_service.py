"""Redis cache service with 60-minute TTL."""

import json
from typing import Any

from redis.asyncio import Redis

from models.schemas import CountryMetrics
from utils.logger import log_cache_event

CACHE_TTL = 3600  # 60 minutes


def _cache_key(country: str) -> str:
    """Normalize country name for cache key."""
    return f"country:{country.lower().strip()}"


async def get_cached(redis: Redis, country: str) -> CountryMetrics | None:
    """Get cached country metrics. Returns None on miss."""
    key = _cache_key(country)
    try:
        data = await redis.get(key)
        if data:
            log_cache_event("HIT", key)
            return CountryMetrics.model_validate(json.loads(data))
    except Exception:
        pass
    log_cache_event("MISS", key)
    return None


async def set_cached(redis: Redis, metrics: CountryMetrics) -> None:
    """Cache country metrics. Do NOT cache errors."""
    key = _cache_key(metrics.country)
    try:
        await redis.setex(
            key,
            CACHE_TTL,
            json.dumps(metrics.model_dump(mode="json")),
        )
    except Exception:
        pass
