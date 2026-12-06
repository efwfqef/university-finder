"""External data enrichment clients with TTL caching and circuit-breaker fallback."""

from __future__ import annotations

import logging
import time
from typing import Any

import httpx

from university_finder.config import get_settings
from university_finder.domain.budget import FALLBACK_FX_RATES
from university_finder.domain.models import CurrencyCode, DataFreshness

logger = logging.getLogger(__name__)


class _CircuitBreaker:
    """Simple time-windowed circuit breaker per upstream provider group."""

    def __init__(self) -> None:
        self.failures: int = 0
        self.tripped_at: float = 0.0

    def is_open(self) -> bool:
        settings = get_settings()
        return (
            self.failures >= settings.circuit_breaker_threshold
            and (time.monotonic() - self.tripped_at) < settings.circuit_breaker_cooldown_seconds
        )

    def record_failure(self) -> None:
        self.failures += 1
        self.tripped_at = time.monotonic()

    def reset(self) -> None:
        self.failures = 0
        self.tripped_at = 0.0


_fx_breaker = _CircuitBreaker()
_directory_breaker = _CircuitBreaker()
_country_breaker = _CircuitBreaker()

_fx_cache: dict[str, float] | None = None
_fx_cache_ts: float = 0.0
_fx_freshness: DataFreshness = DataFreshness.BUILTIN_FALLBACK

_directory_cache: dict[str, tuple[list[str], list[str]]] = {}
_directory_cache_ts: dict[str, float] = {}
_directory_freshness: DataFreshness = DataFreshness.BUILTIN_FALLBACK

_country_cache: dict[str, tuple[str | None, str | None]] = {}
_country_cache_ts: dict[str, float] = {}
_country_freshness: DataFreshness = DataFreshness.BUILTIN_FALLBACK


def _has_error_envelope(payload: Any) -> bool:
    """Reject HTTP 200 payloads that carry API-level error objects."""
    if isinstance(payload, dict):
        if payload.get("success") is False:
            return True
        if payload.get("errors") or payload.get("error"):
            return True
    elif (
        isinstance(payload, list)
        and payload
        and isinstance(payload[0], dict)
        and "message" in payload[0]
        and len(payload) == 1
    ):
        return True
    return False


# ---------------------------------------------------------------------------
# FX rates
# ---------------------------------------------------------------------------


async def fetch_fx_rates() -> tuple[dict[str, float], DataFreshness]:
    """Fetch live FX rates with caching and circuit-breaker, falling back to builtin rates."""
    global _fx_cache, _fx_cache_ts, _fx_freshness

    settings = get_settings()
    if settings.offline_mode:
        _fx_freshness = DataFreshness.BUILTIN_FALLBACK
        return {k.value: v for k, v in FALLBACK_FX_RATES.items()}, DataFreshness.BUILTIN_FALLBACK

    if _fx_cache is not None and (time.monotonic() - _fx_cache_ts) < settings.fx_cache_ttl_seconds:
        return dict(_fx_cache), _fx_freshness

    if _fx_breaker.is_open():
        logger.warning("FX circuit breaker open, using fallback rates")
        if _fx_cache is not None:
            _fx_freshness = DataFreshness.CACHED
            return dict(_fx_cache), DataFreshness.CACHED
        _fx_freshness = DataFreshness.BUILTIN_FALLBACK
        return {k.value: v for k, v in FALLBACK_FX_RATES.items()}, DataFreshness.BUILTIN_FALLBACK

    supported = [c.value for c in CurrencyCode if c != CurrencyCode.USD]

    # Try Frankfurter API first
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            resp = await client.get(
                settings.frankfurter_url,
                params={"base": "USD", "symbols": ",".join(supported)},
            )
            resp.raise_for_status()
            data = resp.json()
            if not isinstance(data, dict) or _has_error_envelope(data) or "rates" not in data:
                raise ValueError("Invalid Frankfurter response payload")
            rates: dict[str, float] = {"USD": 1.0}
            for code, rate in data.get("rates", {}).items():
                if isinstance(rate, (int, float)) and rate > 0:
                    rates[code] = float(rate)
            for currency in CurrencyCode:
                if currency.value not in rates:
                    rates[currency.value] = FALLBACK_FX_RATES[currency]
            _fx_cache = dict(rates)
            _fx_cache_ts = time.monotonic()
            _fx_freshness = DataFreshness.LIVE
            _fx_breaker.reset()
            return dict(rates), DataFreshness.LIVE
    except Exception:
        logger.warning("Frankfurter API failed, trying Open Exchange Rates", exc_info=True)
        _fx_breaker.record_failure()

    # Try Open Exchange Rates fallback
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            resp = await client.get(settings.open_er_url)
            resp.raise_for_status()
            data = resp.json()
            if not isinstance(data, dict) or _has_error_envelope(data) or "rates" not in data:
                raise ValueError("Invalid Open Exchange Rates payload")
            rates = {"USD": 1.0}
            for code in supported:
                rate = data.get("rates", {}).get(code)
                if isinstance(rate, (int, float)) and rate > 0:
                    rates[code] = float(rate)
            for currency in CurrencyCode:
                if currency.value not in rates:
                    rates[currency.value] = FALLBACK_FX_RATES[currency]
            _fx_cache = dict(rates)
            _fx_cache_ts = time.monotonic()
            _fx_freshness = DataFreshness.LIVE
            _fx_breaker.reset()
            return dict(rates), DataFreshness.LIVE
    except Exception:
        logger.warning("Open Exchange Rates API also failed", exc_info=True)
        _fx_breaker.record_failure()

    if _fx_cache is not None:
        _fx_freshness = DataFreshness.CACHED
        return dict(_fx_cache), DataFreshness.CACHED

    _fx_freshness = DataFreshness.BUILTIN_FALLBACK
    return {k.value: v for k, v in FALLBACK_FX_RATES.items()}, DataFreshness.BUILTIN_FALLBACK


# ---------------------------------------------------------------------------
# Directory (Hipolabs) & Country (World Bank) enrichment
# ---------------------------------------------------------------------------


async def fetch_directory_enrichment(
    institution_name: str,
    country_name: str,
) -> tuple[list[str], list[str], DataFreshness]:
    """Fetch official domains and web pages from Hipolabs Universities API."""
    global _directory_freshness
    settings = get_settings()
    if settings.offline_mode:
        _directory_freshness = DataFreshness.BUILTIN_FALLBACK
        return [], [], DataFreshness.BUILTIN_FALLBACK

    cache_key = f"{institution_name}|{country_name}"
    cached_ts = _directory_cache_ts.get(cache_key, 0.0)
    is_fresh = (time.monotonic() - cached_ts) < settings.directory_cache_ttl_seconds
    if cache_key in _directory_cache and is_fresh:
        cached_domains, cached_pages = _directory_cache[cache_key]
        return list(cached_domains), list(cached_pages), _directory_freshness

    if _directory_breaker.is_open():
        if cache_key in _directory_cache:
            cached_domains, cached_pages = _directory_cache[cache_key]
            return list(cached_domains), list(cached_pages), DataFreshness.CACHED
        return [], [], DataFreshness.BUILTIN_FALLBACK

    query_name = institution_name.split("(")[0].strip()
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            resp = await client.get(
                settings.hipolabs_url,
                params={"name": query_name, "country": country_name},
            )
            resp.raise_for_status()
            data = resp.json()
            if not isinstance(data, list) or _has_error_envelope(data):
                raise ValueError("Invalid Hipolabs directory payload")
            domains: list[str] = []
            pages: list[str] = []
            for entry in data[:3]:
                if not isinstance(entry, dict):
                    continue
                for dom in entry.get("domains") or []:
                    if isinstance(dom, str) and dom.strip() and dom not in domains:
                        domains.append(dom.strip())
                for web in entry.get("web_pages") or []:
                    if isinstance(web, str) and web.strip() and web not in pages:
                        pages.append(web.strip())
            _directory_cache[cache_key] = (domains, pages)
            _directory_cache_ts[cache_key] = time.monotonic()
            _directory_freshness = DataFreshness.LIVE
            _directory_breaker.reset()
            return list(domains), list(pages), DataFreshness.LIVE
    except Exception:
        logger.warning("Hipolabs directory lookup failed", exc_info=True)
        _directory_breaker.record_failure()

    if cache_key in _directory_cache:
        cached_domains, cached_pages = _directory_cache[cache_key]
        return list(cached_domains), list(cached_pages), DataFreshness.CACHED

    _directory_freshness = DataFreshness.BUILTIN_FALLBACK
    return [], [], DataFreshness.BUILTIN_FALLBACK


async def fetch_country_enrichment(
    cca3: str,
) -> tuple[str | None, str | None, DataFreshness]:
    """Fetch World Bank income level and region metadata for a country ISO3 code."""
    global _country_freshness
    settings = get_settings()
    if settings.offline_mode:
        _country_freshness = DataFreshness.BUILTIN_FALLBACK
        return None, None, DataFreshness.BUILTIN_FALLBACK

    key = cca3.strip().upper()
    cached_ts = _country_cache_ts.get(key, 0.0)
    is_fresh = (time.monotonic() - cached_ts) < settings.country_cache_ttl_seconds
    if key in _country_cache and is_fresh:
        income, region = _country_cache[key]
        return income, region, _country_freshness

    if _country_breaker.is_open():
        if key in _country_cache:
            income, region = _country_cache[key]
            return income, region, DataFreshness.CACHED
        return None, None, DataFreshness.BUILTIN_FALLBACK

    try:
        url = settings.worldbank_url_template.format(cca3=key)
        async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
            if (
                not isinstance(data, list)
                or len(data) < 2
                or not isinstance(data[1], list)
                or not data[1]
                or _has_error_envelope(data)
            ):
                raise ValueError("Invalid World Bank country payload")
            record = data[1][0]
            if not isinstance(record, dict):
                raise ValueError("Invalid World Bank country record")
            income = record.get("incomeLevel", {}).get("value")
            region = record.get("region", {}).get("value")
            income_val = str(income) if isinstance(income, str) and income.strip() else None
            region_val = str(region) if isinstance(region, str) and region.strip() else None
            _country_cache[key] = (income_val, region_val)
            _country_cache_ts[key] = time.monotonic()
            _country_freshness = DataFreshness.LIVE
            _country_breaker.reset()
            return income_val, region_val, DataFreshness.LIVE
    except Exception:
        logger.warning("World Bank country enrichment failed", exc_info=True)
        _country_breaker.record_failure()

    if key in _country_cache:
        income, region = _country_cache[key]
        return income, region, DataFreshness.CACHED

    _country_freshness = DataFreshness.BUILTIN_FALLBACK
    return None, None, DataFreshness.BUILTIN_FALLBACK


def get_fx_freshness() -> DataFreshness:
    """Return current FX data freshness status."""
    if get_settings().offline_mode:
        return DataFreshness.BUILTIN_FALLBACK
    return _fx_freshness


def get_directory_freshness() -> DataFreshness:
    """Return current directory enrichment freshness status."""
    if get_settings().offline_mode:
        return DataFreshness.BUILTIN_FALLBACK
    return _directory_freshness


def get_country_freshness() -> DataFreshness:
    """Return current country enrichment freshness status."""
    if get_settings().offline_mode:
        return DataFreshness.BUILTIN_FALLBACK
    return _country_freshness
