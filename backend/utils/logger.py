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


def log_partial_failure(service: str, country: str, error: str) -> None:
    """Log partial failure (API returned error, using fallback)."""
    logger.warning("Partial failure | service=%s | country=%s | error=%s", service, country, error)
