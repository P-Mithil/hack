"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import Redis

from config import Settings
from routes.analyze import router as analyze_router

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage Redis connection lifecycle."""
    app.state.redis = Redis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
    )
    try:
        yield
    finally:
        await app.state.redis.aclose()


app = FastAPI(
    title="Global Relocation & Travel Decision Intelligence Engine",
    description="Analyzes countries by travel risk, healthcare, and environmental stability.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router, prefix="/api", tags=["analyze"])


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}
