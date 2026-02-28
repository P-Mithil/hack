"""Structured logging for the application."""

import logging
import sys
from typing import Any

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger("relocation-engine")


def log_api_call(service: str, duration_ms: float, success: bool = True, **kwargs: Any) -> None:
    """Log external API call with duration."""
    status = "ok" if success else "failed"
    logger.info(
        "API call | service=%s | duration_ms=%.0f | status=%s | %s",
        service,
        duration_ms,
        status,
        " | ".join(f"{k}={v}" for k, v in kwargs.items()) if kwargs else "",
    )


def log_cache_event(event: str, key: str, **kwargs: Any) -> None:
    """Log cache hit/miss."""
    logger.info(
        "Cache %s | key=%s | %s",
        event,
        key,
        " | ".join(f"{k}={v}" for k, v in kwargs.items()) if kwargs else "",
    )


def log_scoring(country: str, **scores: float) -> None:
    """Log scoring computation."""
    logger.info("Scoring | country=%s | %s", country, " | ".join(f"{k}={v:.2f}" for k, v in scores.items()))


def log_scoring_debug(
    country: str,
    temp: float | None,
    aqi: float | None,
    temp_penalty: float,
    aqi_penalty: float,
    env_score: float,
    travel_score: float,
) -> None:
    """Debug log for verifying real values per country."""
    logger.info(
        "Scoring DEBUG | country=%s | Temp=%s | AQI=%s | TempPenalty=%s | AQIPenalty=%s | EnvScore=%.1f | TravelScore=%.1f",
        country,
        temp if temp is not None else "None",
        aqi if aqi is not None else "None",
        temp_penalty,
        aqi_penalty,
        env_score,
        travel_score,
    )


def log_partial_failure(service: str, country: str, error: str) -> None:
    """Log partial failure (API returned error, using fallback)."""
    logger.warning("Partial failure | service=%s | country=%s | error=%s", service, country, error)


def log_aqi_unavailable_reason(message: str) -> None:
    """Log AQI unavailable or weight redistribution."""
    logger.info("AQI unavailable – %s", message)
