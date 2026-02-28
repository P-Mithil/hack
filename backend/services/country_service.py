"""Country data orchestrator - fetches from all APIs concurrently."""

import asyncio
import time
from urllib.parse import quote

import httpx

from models.schemas import CountryMetrics
from services.advisory_service import fetch_advisory
from services.aqi_service import fetch_aqi
from services.cache_service import get_cached, set_cached
from services.health_service import fetch_health_metrics
from services.weather_service import fetch_weather
from utils.logger import log_api_call, log_partial_failure

REST_COUNTRIES_URL = "https://restcountries.com/v3.1/name"


async def _fetch_country_profile(name: str) -> dict | None:
    """Fetch country profile from REST Countries API."""
    start = time.perf_counter()
    encoded = quote(name.strip())
    url = f"{REST_COUNTRIES_URL}/{encoded}?fullText=true&fields=name,capital,population,currencies,region,latlng,cca2"
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(url)
            r.raise_for_status()
            data = r.json()
            duration_ms = (time.perf_counter() - start) * 1000
            log_api_call("rest_countries", duration_ms, success=True)
            if isinstance(data, list) and data:
                c = data[0]
                # Filter out territories (e.g. British Indian Ocean Territory for "India")
                common = c.get("name", {}).get("common", "")
                if common.lower() != name.strip().lower():
                    # Partial match - take first exact match if any
                    for item in data:
                        if item.get("name", {}).get("common", "").lower() == name.strip().lower():
                            c = item
                            break
                return c
            return None
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        log_api_call("rest_countries", duration_ms, success=False)
        log_partial_failure("rest_countries", name, str(e))
        return None


async def fetch_country_metrics(
    country_name: str,
    api_key: str,
    redis,
) -> tuple[CountryMetrics | None, bool]:
    """
    Fetch full metrics for one country.
    Returns (CountryMetrics, from_cache).
    Returns (None, False) if country not found.
    """
    # Check cache
    cached = await get_cached(redis, country_name)
    if cached:
        return (cached, True)

    # Fetch profile first
    profile = await _fetch_country_profile(country_name)
    if not profile:
        return (None, False)

    name = profile.get("name", {}).get("common", country_name)
    capital = (profile.get("capital") or ["N/A"])[0]
    population = profile.get("population") or 0
    region = profile.get("region") or "Unknown"
    latlng = profile.get("latlng") or [0, 0]
    cca2 = profile.get("cca2") or ""

    lat, lon = latlng[0], latlng[1]

    # Fetch weather, AQI, advisory, health in parallel
    async def _no_advisory():
        return None

    async def _no_health():
        return (None, None)

    weather_task = fetch_weather(lat, lon, api_key)
    aqi_task = fetch_aqi(lat, lon, api_key)
    advisory_task = fetch_advisory(cca2) if cca2 else _no_advisory()
    health_task = fetch_health_metrics(cca2) if cca2 else _no_health()

    weather, aqi, advisory, health = await asyncio.gather(weather_task, aqi_task, advisory_task, health_task)

    # Resolve advisory - use default 2 if failed
    advisory_level = advisory
    warnings = []
    if advisory is None and cca2:
        advisory_level = 2.0
        warnings.append("Travel advisory data unavailable")

    # Resolve health
    life_exp, health_pct = (None, None) if not isinstance(health, tuple) else health

    metrics = CountryMetrics(
        country=name,
        capital=capital,
        population=population,
        region=region,
        temperature=weather.get("temp") if isinstance(weather, dict) else None,
        humidity=weather.get("humidity") if isinstance(weather, dict) else None,
        wind_speed=weather.get("wind_speed") if isinstance(weather, dict) else None,
        aqi=aqi,
        advisory_level=advisory_level,
        life_expectancy=life_exp,
        healthcare_pct_gdp=health_pct,
        warnings=warnings,
    )

    # Cache successful result
    await set_cached(redis, metrics)

    return (metrics, False)


async def fetch_all_countries(
    country_names: list[str],
    api_key: str,
    redis,
) -> list[tuple[CountryMetrics | None, bool]]:
    """
    Fetch metrics for all countries concurrently.
    Returns list of (CountryMetrics | None, from_cache) per country.
    """
    tasks = [fetch_country_metrics(name, api_key, redis) for name in country_names]
    return await asyncio.gather(*tasks)
