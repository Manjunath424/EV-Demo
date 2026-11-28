import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "ChargeWise"

    APP_ENV: str = "development"

    DEBUG: bool = False

    DATABASE_URL: str = "sqlite:///./chargewise.db"

    CORS_ALLOWED_ORIGINS: list[str] = [
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ]

    RATE_LIMIT_PER_MINUTE: int = 30

    SEED_DEMO_DATA: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings():

    return Settings()


settings = get_settings()