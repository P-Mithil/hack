"""OpenWeatherMap current weather service."""

import time

import httpx

from utils.logger import log_api_call, log_partial_failure

WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


async def fetch_weather(lat: float, lon: float, api_key: str) -> dict | None:
    """
    Fetch current weather for coordinates.
    Returns dict with temp (C), humidity, wind_speed or None on failure.
    """
    if not api_key:
        return None
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(
                WEATHER_URL,
                params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"},
            )
            r.raise_for_status()
            data = r.json()
            duration_ms = (time.perf_counter() - start) * 1000
            log_api_call("openweather_weather", duration_ms, success=True)
            main = data.get("main", {})
            wind = data.get("wind", {})
            return {
                "temp": main.get("temp"),
                "humidity": main.get("humidity"),
                "wind_speed": wind.get("speed"),
            }
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        log_api_call("openweather_weather", duration_ms, success=False)
        log_partial_failure("weather", f"{lat},{lon}", str(e))
        return None
