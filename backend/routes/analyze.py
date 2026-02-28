"""POST /api/analyze - Full orchestration with caching and metadata."""

import time

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from config import Settings
from models.schemas import AnalyzeRequest, AnalyzeResponse, AnalyzeMetadata
from scoring.ranking_engine import rank_countries
from services.country_service import fetch_all_countries
from utils.logger import log_scoring

router = APIRouter()
settings = Settings()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: Request, body: AnalyzeRequest):
    """
    Analyze countries by travel risk, health infrastructure, and environmental stability.
    Returns ranked list with scores, reasoning, and cache metadata.
    """
    start = time.perf_counter()
    redis = req.app.state.redis
    api_key = settings.openweather_api_key

    # Fetch all countries concurrently
    results = await fetch_all_countries(body.countries, api_key, redis)

    # Check for invalid countries (not found in REST Countries)
    invalid = [
        body.countries[i]
        for i, (metrics, _) in enumerate(results)
        if metrics is None
    ]
    if invalid:
        return JSONResponse(
            status_code=404,
            content={"detail": f"Country not found: {invalid[0]}"},
        )

    # Rank
    ranking = rank_countries(
        results,
        body.riskTolerance,
        body.duration,
    )

    for r in ranking:
        log_scoring(r.country, finalScore=r.finalScore, travel=r.travelRiskScore, health=r.healthScore, env=r.environmentScore)

    cache_hits = sum(1 for _, from_cache in results if from_cache)
    cache_misses = len(results) - cache_hits
    processing_ms = int((time.perf_counter() - start) * 1000)

    return AnalyzeResponse(
        ranking=ranking,
        metadata=AnalyzeMetadata(
            processingTimeMs=processing_ms,
            cacheHits=cache_hits,
            cacheMisses=cache_misses,
        ),
    )
