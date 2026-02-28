"""OpenWeather Air Pollution API service."""

import time

import httpx

from utils.logger import log_api_call, log_partial_failure

AQI_URL = "https://api.openweathermap.org/data/2.5/air_pollution"


def owm_aqi_to_500(owm_aqi: int) -> float:
    """Convert OpenWeatherMap AQI (1-5) to 0-500 scale."""
    if owm_aqi is None or owm_aqi < 1:
        return 0.0
    if owm_aqi > 5:
        return 500.0
    return (owm_aqi - 1) / 4 * 500


async def fetch_aqi(lat: float, lon: float, api_key: str) -> float | None:
    """
    Fetch current air pollution for coordinates.
    Returns AQI on 0-500 scale or None on failure.
    """
    if not api_key:
        return None
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(
                AQI_URL,
                params={"lat": lat, "lon": lon, "appid": api_key},
            )
            r.raise_for_status()
            data = r.json()
            duration_ms = (time.perf_counter() - start) * 1000
            log_api_call("openweather_aqi", duration_ms, success=True)
            lst = data.get("list", [])
            if lst:
                aqi_owm = lst[0].get("main", {}).get("aqi")
                if aqi_owm is not None:
                    return owm_aqi_to_500(int(aqi_owm))
            return None
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        log_api_call("openweather_aqi", duration_ms, success=False)
        log_partial_failure("aqi", f"{lat},{lon}", str(e))
        return None
