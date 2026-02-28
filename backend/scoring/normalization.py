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
