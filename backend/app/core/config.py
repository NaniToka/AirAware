"""Application settings loaded from environment variables with safe defaults."""

import logging
import secrets
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

_DEFAULT_DEV_SECRET = "airaware-dev-secret-change-in-production"


class Settings(BaseSettings):
    """Central configuration for AirAware AI backend services."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AirAware AI"
    app_env: str = "development"
    debug: bool = False
    secret_key: str = Field(
        default=_DEFAULT_DEV_SECRET,
        min_length=16,
    )
    allowed_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000"
    )

    database_url: str = "sqlite:///./airaware.db"
    redis_url: str = ""

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_timeout_seconds: float = 15.0

    open_meteo_air_quality_url: str = (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
    )
    open_meteo_weather_url: str = "https://api.open-meteo.com/v1/forecast"
    open_meteo_geocoding_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    http_timeout_seconds: float = 8.0
    cache_ttl_seconds: int = 600
    stale_threshold_hours: int = 6

    rate_limit_requests_per_minute: int = 120
    ai_rate_limit_per_minute: int = 30

    frontend_dist_dir: str = str(
        Path(__file__).resolve().parents[3] / "frontend" / "dist"
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """Normalize Render postgres:// URLs for SQLAlchemy psycopg driver."""
        if not value:
            return "sqlite:///./airaware.db"
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+psycopg://", 1)
        if value.startswith("postgresql://") and "+psycopg" not in value:
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value

    @model_validator(mode="after")
    def harden_production_secret(self) -> "Settings":
        """Replace the placeholder dev secret with a cryptographically random key in production."""
        if self.is_production and self.secret_key == _DEFAULT_DEV_SECRET:
            logger.warning(
                "SECRET_KEY was left at development default in production; "
                "generating an ephemeral high-entropy secret for this process."
            )
            self.secret_key = secrets.token_urlsafe(48)
        return self

    @property
    def cors_origins(self) -> List[str]:
        """Return parsed list of trusted CORS origins."""
        return [
            origin.strip()
            for origin in self.allowed_origins.split(",")
            if origin.strip()
        ]

    @property
    def is_production(self) -> bool:
        """Indicate whether the service is running in production mode."""
        return self.app_env.lower() in {"prod", "production"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
