"""Analyze route - placeholder, will be implemented in route todo."""

from fastapi import APIRouter

router = APIRouter()


@router.post("/analyze")
async def analyze():
    """Placeholder - full implementation in route todo."""
    return {"ranking": [], "metadata": {"processingTimeMs": 0, "cacheHits": 0, "cacheMisses": 0}}
