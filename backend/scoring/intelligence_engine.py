"""Derived intelligence metrics: Travel Risk, Health, Environmental scores."""

from models.schemas import CountryMetrics
from scoring.normalization import (
    normalize_advisory,
    normalize_aqi,
    normalize_healthcare_pct,
    normalize_humidity,
    normalize_life_expectancy,
    normalize_population_dynamic,
    normalize_temperature,
    normalize_wind,
)


def compute_travel_risk_score(metrics: CountryMetrics) -> float:
    """
    Travel Risk Score (0-100). Higher = lower risk.
    Inputs: temperature extremes, AQI severity, advisory level.
    """
    base = 100.0
    # Advisory penalty
    adv_norm = normalize_advisory(metrics.advisory_level)
    if adv_norm is not None:
        base = adv_norm  # Use advisory as base (higher adv_norm = better)
    else:
        base = 80.0  # Default if missing

    # AQI penalty
    aqi_norm = normalize_aqi(metrics.aqi)
    if aqi_norm is not None:
        base = (base + aqi_norm) / 2
    else:
        base = (base + 70) / 2  # Slight penalty for missing

    # Temperature extremes penalty
    temp_norm = normalize_temperature(metrics.temperature)
    if temp_norm is not None:
        base = (base + temp_norm) / 2

    return min(100, max(0, base))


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
        return 50.0
    return min(100, max(0, total / weight_sum))


def compute_environment_score(metrics: CountryMetrics) -> float:
    """
    Environmental Stability Score (0-100).
    Inputs: AQI, wind speed (volatility), humidity.
    """
    aqi_norm = normalize_aqi(metrics.aqi)
    wind_norm = normalize_wind(metrics.wind_speed)
    humidity_norm = normalize_humidity(metrics.humidity)

    # 0.5 * aqi + 0.25 * (100 - wind) + 0.25 * humidity_stability
    total = 0.0
    weight_sum = 0.0

    if aqi_norm is not None:
        total += 0.5 * aqi_norm
        weight_sum += 0.5
    if wind_norm is not None:
        total += 0.25 * wind_norm  # wind_norm already inverse (high wind = low score)
        weight_sum += 0.25
    if humidity_norm is not None:
        total += 0.25 * humidity_norm
        weight_sum += 0.25

    if weight_sum == 0:
        return 50.0
    return min(100, max(0, total / weight_sum))
