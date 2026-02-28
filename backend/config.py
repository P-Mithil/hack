"""Application configuration using pydantic-settings."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Support .env in backend/ when running from project root
_backend_dir = Path(__file__).resolve().parent
_env_path = _backend_dir / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=str(_env_path) if _env_path.exists() else ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    openweather_api_key: str = ""
    redis_url: str = "redis://localhost:6379"
