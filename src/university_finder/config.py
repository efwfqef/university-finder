"""Application configuration loaded from environment variables with safe defaults."""

from __future__ import annotations

import math
import os
from functools import lru_cache

from pydantic import BaseModel, ConfigDict, Field


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    return default


def _env_int(name: str, default: int, *, minimum: int = 1) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        parsed = int(raw.strip())
    except ValueError:
        return default
    return parsed if parsed >= minimum else default


def _env_float(name: str, default: float, *, minimum: float = 0.1) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        parsed = float(raw.strip())
    except ValueError:
        return default
    if not math.isfinite(parsed) or parsed < minimum:
        return default
    return parsed


def _env_str(name: str, default: str) -> str:
    raw = os.getenv(name)
    if raw is None:
        return default
    stripped = raw.strip()
    return stripped if stripped else default


class Settings(BaseModel):
    """Immutable runtime settings for the University Finder application."""

    model_config = ConfigDict(frozen=True)

    offline_mode: bool = False
    http_timeout_seconds: float = Field(default=3.0, gt=0)
    fx_cache_ttl_seconds: int = Field(default=21600, ge=1)
    country_cache_ttl_seconds: int = Field(default=86400, ge=1)
    directory_cache_ttl_seconds: int = Field(default=86400, ge=1)
    circuit_breaker_threshold: int = Field(default=2, ge=1)
    circuit_breaker_cooldown_seconds: int = Field(default=300, ge=1)
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)

    frankfurter_url: str = "https://api.frankfurter.dev/v1/latest"
    open_er_url: str = "https://open.er-api.com/v6/latest/USD"
    hipolabs_url: str = "http://universities.hipolabs.com/search"
    worldbank_url_template: str = "https://api.worldbank.org/v2/country/{cca3}?format=json"

    fallback_fx_date: str = "2026-11-27"
    stretch_budget_multiplier: float = Field(default=1.15, ge=1.0)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Build and cache application settings from environment variables."""
    return Settings(
        offline_mode=_env_bool("UF_OFFLINE_MODE", False),
        http_timeout_seconds=_env_float("UF_HTTP_TIMEOUT_SECONDS", 3.0, minimum=0.1),
        fx_cache_ttl_seconds=_env_int("UF_FX_CACHE_TTL_SECONDS", 21600, minimum=1),
        country_cache_ttl_seconds=_env_int("UF_COUNTRY_CACHE_TTL_SECONDS", 86400, minimum=1),
        directory_cache_ttl_seconds=_env_int("UF_DIRECTORY_CACHE_TTL_SECONDS", 86400, minimum=1),
        circuit_breaker_threshold=_env_int("UF_CIRCUIT_BREAKER_THRESHOLD", 2, minimum=1),
        circuit_breaker_cooldown_seconds=_env_int(
            "UF_CIRCUIT_BREAKER_COOLDOWN_SECONDS", 300, minimum=1
        ),
        host=_env_str("UF_HOST", "127.0.0.1"),
        port=_env_int("UF_PORT", 8000, minimum=1),
        frankfurter_url=_env_str(
            "UF_FRANKFURTER_URL", "https://api.frankfurter.dev/v1/latest"
        ),
        open_er_url=_env_str("UF_OPEN_ER_URL", "https://open.er-api.com/v6/latest/USD"),
        hipolabs_url=_env_str("UF_HIPOLABS_URL", "http://universities.hipolabs.com/search"),
        worldbank_url_template=_env_str(
            "UF_WORLDBANK_URL_TEMPLATE",
            "https://api.worldbank.org/v2/country/{cca3}?format=json",
        ),
    )
