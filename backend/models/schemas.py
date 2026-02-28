"""Pydantic schemas for request/response and internal data models."""

from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """Request body for POST /api/analyze."""

    countries: list[str] = Field(..., min_length=1, description="Country names to analyze")
    riskTolerance: Literal["Low", "Moderate", "High"] = "Moderate"
    duration: Literal["Short-term", "Long-term"] = "Long-term"


class CountryMetrics(BaseModel):
    """Internal normalized country data - no raw API responses."""

    country: str
    capital: str
    population: int
    region: str
    temperature: float | None = None  # °C
    humidity: float | None = None
    wind_speed: float | None = None
    aqi: float | None = None  # 0-500 scale (converted from OWM 1-5)
    advisory_level: float | None = None  # 0-5
    life_expectancy: float | None = None
    healthcare_pct_gdp: float | None = None
    warnings: list[str] = Field(default_factory=list)


class RankedCountry(BaseModel):
    """Single country in the ranking response."""

    country: str
    finalScore: float
    travelRiskScore: float
    healthScore: float
    environmentScore: float
    reasoning: str
    warnings: list[str] = Field(default_factory=list)
    cacheStatus: Literal["HIT", "MISS"]


class AnalyzeMetadata(BaseModel):
    """Response metadata."""

    processingTimeMs: int
    cacheHits: int
    cacheMisses: int


class AnalyzeResponse(BaseModel):
    """Full response for POST /api/analyze."""

    ranking: list[RankedCountry]
    metadata: AnalyzeMetadata
