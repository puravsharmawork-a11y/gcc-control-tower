"""Application configuration via pydantic-settings.

Values are read from real environment variables first, then from
``apps/api/.env`` (resolved relative to this file, so it works no matter which
folder you start the server from).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"  # apps/api/.env

_INSECURE_DEFAULT_SECRET = "changeme-please-set-in-env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "GCC Control Tower API"
    ENVIRONMENT: str = "development"  # development | test | production
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = _INSECURE_DEFAULT_SECRET
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    ALGORITHM: str = "HS256"
    CORS_ORIGINS: str = "http://localhost:3000"

    # Database (must match docker-compose defaults: gcc_user / gcc_password)
    DATABASE_URL: str = (
        "postgresql+asyncpg://gcc_user:gcc_password@localhost:5432/gcc_control_tower"
    )
    DB_ECHO: bool = False

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 300

    # OpenAI (optional - the Ask AI page falls back to canned answers without a key)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    @model_validator(mode="after")
    def _refuse_insecure_production_config(self) -> "Settings":
        if self.ENVIRONMENT.lower() == "production":
            if self.SECRET_KEY == _INSECURE_DEFAULT_SECRET or len(self.SECRET_KEY) < 32:
                raise ValueError(
                    "SECRET_KEY must be set to a random value of at least 32 characters "
                    "when ENVIRONMENT=production."
                )
        return self

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def asyncpg_dsn(self) -> str:
        """Plain ``postgresql://`` URL for libraries that talk to asyncpg directly."""
        return self.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings: Settings = get_settings()
