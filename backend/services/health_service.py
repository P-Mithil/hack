"""World Bank API for life expectancy and healthcare expenditure."""

import time

import httpx

from utils.logger import log_api_call, log_partial_failure

WB_BASE = "https://api.worldbank.org/v2/country"
LE_INDICATOR = "SP.DYN.LE00.IN"
HEALTH_INDICATOR = "SH.XPD.CHEX.GD.ZS"


async def _fetch_indicator(cca2: str, indicator: str) -> float | None:
    """Fetch single World Bank indicator for country."""
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            url = f"{WB_BASE}/{cca2.lower()}/indicator/{indicator}"
            r = await client.get(url, params={"format": "json", "date": "2022"})
            r.raise_for_status()
            data = r.json()
            duration_ms = (time.perf_counter() - start) * 1000
            name = "life_expectancy" if indicator == LE_INDICATOR else "healthcare"
            log_api_call(f"worldbank_{name}", duration_ms, success=True)
            # Response: [metadata, [{"value": 71.69, ...}]]
            if len(data) >= 2 and isinstance(data[1], list) and data[1]:
                val = data[1][0].get("value")
                if val is not None:
                    return float(val)
            return None
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        name = "life_expectancy" if indicator == LE_INDICATOR else "healthcare"
        log_api_call(f"worldbank_{name}", duration_ms, success=False)
        log_partial_failure(name, cca2, str(e))
        return None


async def fetch_health_metrics(cca2: str) -> tuple[float | None, float | None]:
    """
    Fetch life expectancy and healthcare % GDP for country.
    Returns (life_expectancy, healthcare_pct_gdp).
    """
    import asyncio

    le, health = await asyncio.gather(
        _fetch_indicator(cca2, LE_INDICATOR),
        _fetch_indicator(cca2, HEALTH_INDICATOR),
    )
    return (le, health)
