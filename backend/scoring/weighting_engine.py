"""Dynamic weighting based on risk tolerance and duration."""

from typing import Literal


def get_weights(
    risk_tolerance: Literal["Low", "Moderate", "High"],
    duration: Literal["Short-term", "Long-term"],
) -> tuple[float, float, float]:
    """
    Returns (travel_weight, health_weight, env_weight).
    Weights sum to 1.0.
    """
    matrix = {
        ("Low", "Short-term"): (0.5, 0.25, 0.25),
        ("Low", "Long-term"): (0.4, 0.4, 0.2),
        ("Moderate", "Short-term"): (0.33, 0.33, 0.34),
        ("Moderate", "Long-term"): (0.3, 0.45, 0.25),
        ("High", "Short-term"): (0.25, 0.35, 0.4),
        ("High", "Long-term"): (0.2, 0.5, 0.3),
    }
    key = (risk_tolerance, duration)
    return matrix.get(key, (0.33, 0.33, 0.34))
