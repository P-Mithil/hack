"""Min-Max normalization to 0-100 scale. All metrics use global bounds."""

# Global bounds from spec
AQI_MIN, AQI_MAX = 0, 500
TEMP_MIN, TEMP_MAX = -20, 50
LIFE_EXP_MIN, LIFE_EXP_MAX = 50, 90
HEALTH_PCT_MIN, HEALTH_PCT_MAX = 0, 15
ADVISORY_MIN, ADVISORY_MAX = 0, 5
WIND_MIN, WIND_MAX = 0, 50  # m/s
HUMIDITY_MIN, HUMIDITY_MAX = 0, 100


def normalize(value: float, min_val: float, max_val: float, inverse: bool = False) -> float:
    """
    Min-Max scaling: (value - min) / (max - min) * 100
    Clamped to [0, 100].
    If inverse=True, higher raw value = lower score (e.g. AQI).
    """
    if max_val <= min_val:
        return 50.0
    raw = (value - min_val) / (max_val - min_val) * 100
    raw = max(0, min(100, raw))
    return 100 - raw if inverse else raw


def normalize_aqi(aqi: float | None) -> float | None:
    """AQI 0-500: higher = worse. Returns 0-100 where higher = better."""
    if aqi is None:
        return None
    return normalize(aqi, AQI_MIN, AQI_MAX, inverse=True)


def normalize_temperature(temp: float | None) -> float | None:
    """Temperature -20 to 50°C. Optimal around 15-25. Penalize extremes."""
    if temp is None:
        return None
    # Simple linear: 20°C = 100, extremes = lower
    # Center at 20: score = 100 - |temp - 20| * 2 (capped)
    centered = 20
    diff = abs(temp - centered)
    score = max(0, 100 - diff * 2.5)  # 40° diff = 0
    return min(100, score)


def normalize_life_expectancy(value: float | None) -> float | None:
    """Life expectancy 50-90 years."""
    if value is None:
        return None
    return normalize(value, LIFE_EXP_MIN, LIFE_EXP_MAX)


def normalize_healthcare_pct(value: float | None) -> float | None:
    """Healthcare % of GDP 0-15%."""
    if value is None:
        return None
    return normalize(value, HEALTH_PCT_MIN, HEALTH_PCT_MAX)


def normalize_advisory(level: float | None) -> float | None:
    """Advisory 0-5: higher = worse. Returns 0-100 where higher = better."""
    if level is None:
        return None
    return normalize(level, ADVISORY_MIN, ADVISORY_MAX, inverse=True)


def normalize_population_dynamic(value: float, min_pop: float, max_pop: float) -> float:
    """Population pressure: higher population = more pressure = lower score."""
    if max_pop <= min_pop:
        return 50.0
    # Higher population = lower score (inverse)
    return normalize(value, min_pop, max_pop, inverse=True)


def normalize_wind(speed: float | None) -> float | None:
    """Wind speed 0-50 m/s. Higher = more volatility = lower score."""
    if speed is None:
        return None
    return normalize(speed, WIND_MIN, WIND_MAX, inverse=True)


def normalize_humidity(humidity: float | None) -> float | None:
    """Humidity 0-100. Optimal around 50, extremes = lower stability."""
    if humidity is None:
        return None
    # Distance from 50: 50 = best
    diff = abs(humidity - 50)
    return max(0, 100 - diff * 2)


# --- Travel risk penalty helpers (additive from base 100) ---


def get_temperature_penalty(temp: float | None) -> float:
    """
    Temperature penalty for travel risk.
    temp < 0 or > 40 → -20; 0-10 or 30-40 → -10; 10-30 → 0.
    Returns 0 if temp is None.
    """
    if temp is None:
        return 0.0
    if temp < 0 or temp > 40:
        return -20.0
    if 10 <= temp <= 30:
        return 0.0
    return -10.0  # 0-10 or 30-40


def get_aqi_penalty(aqi: float | None) -> float:
    """
    AQI penalty for travel risk.
    AQI <= 50 → 0; 51-100 → -10; 101-150 → -25; > 150 → -40.
    Returns 0 if aqi is None.
    """
    if aqi is None:
        return 0.0
    if aqi <= 50:
        return 0.0
    if aqi <= 100:
        return -10.0
    if aqi <= 150:
        return -25.0
    return -40.0


def get_advisory_penalty(level: float | None) -> float:
    """
    Advisory penalty for travel risk.
    Map API level (0-5) to 1-4: Level 1 → 0, Level 2 → -15, Level 3 → -35, Level 4 → -60.
    Returns 0 if level is None.
    """
    if level is None:
        return 0.0
    # Map 0-5 to 1-4 for penalty lookup
    if level <= 1.5:
        return 0.0
    if level <= 2.5:
        return -15.0
    if level <= 3.5:
        return -35.0
    return -60.0
