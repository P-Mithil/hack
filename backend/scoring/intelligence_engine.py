"""Derived intelligence metrics: Travel Risk, Health, Environmental scores."""

from models.schemas import CountryMetrics
from scoring.normalization import (
    get_advisory_penalty,
    get_aqi_penalty,
    get_temperature_penalty,
    normalize_healthcare_pct,
    normalize_life_expectancy,
    normalize_population_dynamic,
)
from utils.logger import log_aqi_unavailable_reason


def compute_travel_risk_score(metrics: CountryMetrics) -> float:
    """
    Travel Risk Score (0-100). Higher = lower risk.
    Dynamic penalty-based: AQI, temperature extremes, travel advisory.
    If AQI unavailable: skip AQI penalty (no artificial penalty).
    """
    base = 100.0
    temp_penalty = get_temperature_penalty(metrics.temperature)
    aqi_penalty = get_aqi_penalty(metrics.aqi)
    if metrics.aqi is None:
        log_aqi_unavailable_reason("AQI penalty skipped")
    advisory_penalty = get_advisory_penalty(metrics.advisory_level)

    raw_score = base + temp_penalty + aqi_penalty + advisory_penalty
    return min(100.0, max(0.0, raw_score))


def compute_health_score(
    metrics: CountryMetrics,
    pop_min: float,
    pop_max: float,
) -> float:
    """
    Health Infrastructure Score (0-100).
    Weighted: healthcare 40%, life_exp 40%, population 20%.
    """
    health_norm = normalize_healthcare_pct(metrics.healthcare_pct_gdp)
    life_norm = normalize_life_expectancy(metrics.life_expectancy)
    pop_norm = normalize_population_dynamic(metrics.population, pop_min, pop_max)

    weights = [(0.4, health_norm), (0.4, life_norm), (0.2, pop_norm)]
    total = 0.0
    weight_sum = 0.0

    for w, val in weights:
        if val is not None:
            total += w * val
            weight_sum += w

    if weight_sum == 0:
        return 0.0
    return min(100, max(0, total / weight_sum))


def compute_environment_score(metrics: CountryMetrics) -> float:
    """
    Environmental Stability Score (0-100).
    Uses: AQI, temp deviation, wind, humidity.
    When AQI unavailable: exclude from weighting, redistribute proportionally across
    temp (0.2), wind (0.2), humidity (0.2). No artificial penalty or boost.
    """
    def _clamp(v: float, lo: float = 0, hi: float = 100) -> float:
        return max(lo, min(hi, v))

    total = 0.0
    weight_sum = 0.0

    # AQI stability (0-500 -> 0-100, higher AQI = lower stability)
    if metrics.aqi is not None:
        normalized_aqi = (metrics.aqi / 500) * 100
        aqi_stability = _clamp(100 - normalized_aqi)
        total += 0.4 * aqi_stability
        weight_sum += 0.4
    else:
        log_aqi_unavailable_reason("redistributing environmental weights")

    # Temp stability (22C ideal)
    if metrics.temperature is not None:
        temp_stability = _clamp(100 - abs(metrics.temperature - 22) * 4)
        total += 0.2 * temp_stability
        weight_sum += 0.2

    # Wind stability (0-20 m/s)
    if metrics.wind_speed is not None:
        wind_stability = _clamp(100 - metrics.wind_speed * 5)
        total += 0.2 * wind_stability
        weight_sum += 0.2

    # Humidity stability (50 ideal)
    if metrics.humidity is not None:
        humidity_stability = _clamp(100 - abs(metrics.humidity - 50) * 1.5)
        total += 0.2 * humidity_stability
        weight_sum += 0.2

    if weight_sum == 0:
        return 0.0
    return _clamp(total / weight_sum)
