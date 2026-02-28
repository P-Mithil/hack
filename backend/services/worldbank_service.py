"""World Bank API for life expectancy and healthcare expenditure."""

import asyncio
import time
from typing import Any

import httpx

from utils.logger import log_api_call, log_partial_failure

WB_BASE = "https://api.worldbank.org/v2/country"
LE_INDICATOR = "SP.DYN.LE00.IN"
HEALTH_INDICATOR = "SH.XPD.CHEX.GD.ZS"
TIMEOUT = 10.0

# In-flight task cache to avoid duplicate concurrent calls for same country
_inflight: dict[str, asyncio.Task[dict[str, float | None]]] = {}


def _extract_latest_value(data: list[Any]) -> float | None:
    """
    Extract the most recent non-null value from World Bank API response.
    Response: [metadata, [{"value": 71.69, "date": "2023"}, ...]] - newest first.
    """
    if len(data) < 2 or not isinstance(data[1], list):
        return None
    for item in data[1]:
        if isinstance(item, dict):
            val = item.get("value")
            if val is not None:
                try:
                    return float(val)
                except (TypeError, ValueError):
                    pass
    return None


async def _fetch_indicator(cca2: str, indicator: str) -> float | None:
    """Fetch single World Bank indicator; returns latest available year's value."""
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            url = f"{WB_BASE}/{cca2.lower()}/indicator/{indicator}"
            r = await client.get(url, params={"format": "json"})
            r.raise_for_status()
            data = r.json()
            duration_ms = (time.perf_counter() - start) * 1000
            name = "life_expectancy" if indicator == LE_INDICATOR else "healthcare"
            log_api_call(f"worldbank_{name}", duration_ms, success=True)
            return _extract_latest_value(data)
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        name = "life_expectancy" if indicator == LE_INDICATOR else "healthcare"
        log_api_call(f"worldbank_{name}", duration_ms, success=False)
        log_partial_failure(name, cca2, str(e))
        return None


async def _fetch_impl(cca2: str) -> dict[str, float | None]:
    """Internal: fetch both indicators concurrently."""
    le, health = await asyncio.gather(
        _fetch_indicator(cca2, LE_INDICATOR),
        _fetch_indicator(cca2, HEALTH_INDICATOR),
    )
    return {
        "life_expectancy": le,
        "healthcare_expenditure": health,
    }


async def fetch_health_metrics(cca2: str) -> dict[str, float | None]:
    """
    Fetch life expectancy and healthcare % GDP for country.
    Returns latest available year for each indicator.
    Returns clean structure: {"life_expectancy": 82.3, "healthcare_expenditure": 11.4}
    Never returns raw World Bank API response.
    Deduplicates concurrent calls for the same country.
    """
    key = cca2.lower()
    if key in _inflight:
        return await _inflight[key]
    task = asyncio.create_task(_fetch_impl(cca2))
    _inflight[key] = task
    try:
        return await task
    finally:
        _inflight.pop(key, None)
