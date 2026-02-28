"""Ranking and explainability."""

from typing import Literal

from models.schemas import CountryMetrics, RankedCountry
from scoring.intelligence_engine import (
    compute_environment_score,
    compute_health_score,
    compute_travel_risk_score,
)
from scoring.normalization import get_aqi_penalty, get_temperature_penalty
from scoring.weighting_engine import get_weights
from utils.logger import log_scoring, log_scoring_debug


def _generate_reasoning(
    metrics: CountryMetrics,
    travel_score: float,
    health_score: float,
    env_score: float,
) -> str:
    """Generate reasoning referencing at least 2 contributing factors."""
    factors = []

    if metrics.aqi is None:
        factors.append("Environmental score calculated without AQI due to API limitations")

    if metrics.advisory_level is not None:
        if metrics.advisory_level >= 4:
            factors.append("elevated advisory risk (Level 4+)")
        elif metrics.advisory_level <= 1.5:
            factors.append("low advisory risk")
    if metrics.aqi is not None:
        if metrics.aqi > 200:
            factors.append(f"high AQI ({int(metrics.aqi)})")
        elif metrics.aqi < 50:
            factors.append("good air quality")
    if metrics.healthcare_pct_gdp is not None and metrics.healthcare_pct_gdp >= 10:
        factors.append(f"strong healthcare infrastructure ({metrics.healthcare_pct_gdp:.1f}% GDP)")
    elif metrics.healthcare_pct_gdp is not None and metrics.healthcare_pct_gdp < 5:
        factors.append("limited healthcare spending")
    if metrics.life_expectancy is not None and metrics.life_expectancy >= 80:
        factors.append("high life expectancy")
    if metrics.temperature is not None and (metrics.temperature < 0 or metrics.temperature > 40):
        factors.append("extreme temperatures")

    if len(factors) >= 2:
        if travel_score >= 70 and health_score >= 70:
            return "Strong " + factors[0] + " and " + factors[1] + "."
        return "Ranked lower due to " + factors[0] + " and " + factors[1] + "."
    if factors:
        return factors[0].capitalize() + "."
    return "Moderate across travel risk, health, and environment."


def rank_countries(
    metrics_list: list[tuple[CountryMetrics, bool]],
    risk_tolerance: Literal["Low", "Moderate", "High"],
    duration: Literal["Short-term", "Long-term"],
) -> list[RankedCountry]:
    """
    Compute final scores, rank descending, generate reasoning.
    metrics_list: [(CountryMetrics, from_cache), ...]
    """
    # Population bounds for dynamic normalization
    valid = [m for m, _ in metrics_list if m is not None]
    if not valid:
        return []

    pop_min = min(m.population for m in valid)
    pop_max = max(m.population for m in valid)
    if pop_max <= pop_min:
        pop_max = pop_min + 1

    travel_w, health_w, env_w = get_weights(risk_tolerance, duration)

    results = []
    for metrics, from_cache in metrics_list:
        if metrics is None:
            continue

        travel_score = compute_travel_risk_score(metrics)
        health_score = compute_health_score(metrics, pop_min, pop_max)
        env_score = compute_environment_score(metrics)

        # Debug log to verify real values
        log_scoring_debug(
            country=metrics.country,
            temp=metrics.temperature,
            aqi=metrics.aqi,
            temp_penalty=get_temperature_penalty(metrics.temperature),
            aqi_penalty=get_aqi_penalty(metrics.aqi),
            env_score=env_score,
            travel_score=travel_score,
        )

        final_score = travel_w * travel_score + health_w * health_score + env_w * env_score
        reasoning = _generate_reasoning(metrics, travel_score, health_score, env_score)

        results.append(
            RankedCountry(
                country=metrics.country,
                finalScore=round(final_score, 1),
                travelRiskScore=round(travel_score, 1),
                healthScore=round(health_score, 1),
                environmentScore=round(env_score, 1),
                reasoning=reasoning,
                warnings=metrics.warnings,
                cacheStatus="HIT" if from_cache else "MISS",
            )
        )

    results.sort(key=lambda x: x.finalScore, reverse=True)
    return results
