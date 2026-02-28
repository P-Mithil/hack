"""Open-Meteo API service. No API key required. Free tier."""

import time

import httpx

from utils.logger import log_api_call, log_partial_failure

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_QUALITY_URL = "https://air-quality.api.open-meteo.com/v1/air-quality"


async def fetch_weather(lat: float, lon: float) -> dict | None:
    """
    Fetch current weather for coordinates.
    Uses: GET https://api.open-meteo.com/v1/forecast
    Params: latitude, longitude, current=temperature_2m,relative_humidity_2m,wind_speed_10m, timezone=auto
    Returns normalized: {temperature, humidity, wind_speed} or None on failure.
    """
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(
                WEATHER_URL,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
                    "timezone": "auto",
                },
            )
            duration_ms = (time.perf_counter() - start) * 1000
            if r.status_code != 200:
                log_api_call("openmeteo_weather", duration_ms, success=False)
                log_partial_failure("openmeteo_weather", f"{lat},{lon}", f"HTTP {r.status_code}: {r.text}")
                return None
            data = r.json()
            log_api_call("openmeteo_weather", duration_ms, success=True)
            current = data.get("current", {})
            wind_kmh = current.get("wind_speed_10m")
            # Convert km/h to m/s for scoring (expects m/s)
            wind_ms = wind_kmh / 3.6 if wind_kmh is not None else None
            return {
                "temperature": current.get("temperature_2m"),
                "humidity": current.get("relative_humidity_2m"),
                "wind_speed": wind_ms,
            }
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        log_api_call("openmeteo_weather", duration_ms, success=False)
        log_partial_failure("openmeteo_weather", f"{lat},{lon}", str(e))
        return None


async def fetch_aqi(lat: float, lon: float) -> float | None:
    """
    Fetch current air quality (US AQI 0-500) for coordinates.
    Uses: GET https://air-quality.api.open-meteo.com/v1/air-quality
    Params: latitude, longitude, current=us_aqi
    Returns AQI on 0-500 scale or None on failure.
    """
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(
                AIR_QUALITY_URL,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "us_aqi",
                },
            )
            duration_ms = (time.perf_counter() - start) * 1000
            if r.status_code != 200:
                log_api_call("openmeteo_aqi", duration_ms, success=False)
                log_partial_failure("openmeteo_aqi", f"{lat},{lon}", f"HTTP {r.status_code}: {r.text}")
                return None
            data = r.json()
            log_api_call("openmeteo_aqi", duration_ms, success=True)
            current = data.get("current", {})
            val = current.get("us_aqi")
            if val is not None:
                return float(val)
            return None
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        log_api_call("openmeteo_aqi", duration_ms, success=False)
        log_partial_failure("openmeteo_aqi", f"{lat},{lon}", str(e))
        return None
