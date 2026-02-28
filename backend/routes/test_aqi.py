"""Debug routes: test-aqi and test-weather using Open-Meteo (no API key)."""

import httpx

from fastapi import APIRouter, HTTPException

from services.openmeteo_service import fetch_aqi, fetch_weather

router = APIRouter(tags=["debug"])

AIR_QUALITY_URL = "https://air-quality.api.open-meteo.com/v1/air-quality"

# City -> (lat, lon) for test routes (Open-Meteo uses coords)
CITY_COORDS = {
    "berlin": (52.52, 13.41),
    "delhi": (28.61, 77.21),
    "oslo": (59.91, 10.75),
    "ottawa": (45.42, -75.69),
    "new delhi": (28.61, 77.21),
}


@router.get("/test-weather/{city}")
async def test_weather(city: str):
    """
    Standalone weather test: fetch weather for city via Open-Meteo.
    Uses predefined city coords. Returns raw weather JSON.
    """
    key = city.strip().lower()
    if key not in CITY_COORDS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown city. Use one of: {list(CITY_COORDS.keys())}",
        )
    lat, lon = CITY_COORDS[key]
    weather = await fetch_weather(lat, lon)
    if weather is None:
        raise HTTPException(status_code=502, detail="Open-Meteo weather fetch failed")
    return {"city": city, "lat": lat, "lon": lon, "weather_response": weather}


@router.get("/test-aqi/{city}")
async def test_aqi(city: str):
    """
    Standalone AQI test: fetch raw AQI for city via Open-Meteo Air Quality API.
    Uses predefined city coords. Returns raw AQI JSON.
    """
    key = city.strip().lower()
    if key not in CITY_COORDS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown city. Use one of: {list(CITY_COORDS.keys())}",
        )
    lat, lon = CITY_COORDS[key]
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(
                AIR_QUALITY_URL,
                params={"latitude": lat, "longitude": lon, "current": "us_aqi"},
            )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AQI fetch failed: {e}")
    try:
        aqi_response = r.json()
    except Exception:
        aqi_response = {"raw_text": r.text, "status_code": r.status_code}
    return {"city": city, "lat": lat, "lon": lon, "aqi_response": aqi_response}
