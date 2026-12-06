# Global Post-9th & Post-11th University, College & Major Finder

Production web application helping **9th-grade** (`post-9th` colleges, technical lyceums, early-college, and vocational pathways) and **11th-grade** (`post-11th` direct-entry universities, foundation years, and *Studienkolleg* bridges) students decide where in the world to apply and which major or profession to pursue.

## Features

- **Dual Grade-Track Catalog**: 14 popular countries, 12 school subjects, 12 extracurricular activities, 20 majors/professions, and 33 curated institutions (`14 post-9th` + `19 post-11th`).
- **2-Axis Subject Evaluation**: Independent 1–5 **Knowledge** and **Enjoyment** ratings per subject to surface core fits, growth passions, and burnout risks.
- **5-Category Cost & FX Engine**: Explicit accounting for `tuition_fees`, `travel_commute`, `food`, `entertainment`, and `activities` across 11 currencies (`USD`, `EUR`, `GBP`, `CAD`, `AUD`, `JPY`, `SGD`, `KRW`, `CHF`, `CZK`, `PLN`) with exact `Decimal` stretch-budget classification (`1.15x`).
- **3-Part Schedule & Country Guidance**: Detailed `how_it_works`, `what_is_required` (including post-9th minor/guardian rules and post-11th 11-year vs. 12-year bridges), and `when_it_takes_place` (daily blocks, admissions milestones, visa lead time).
- **Resilient Live Enrichment**: Built-in catalog fallback when `UF_OFFLINE_MODE=1` or external providers are unavailable.

## Architecture

```text
src/university_finder/
├── config.py              # Settings, env vars, HTTP timeouts, cache TTLs, circuit-breaker config
├── domain/
│   ├── models.py          # Strict Pydantic v2 schemas & 5-category cost invariants
│   ├── budget.py          # FX conversion, 5-category breakdown builder, budget-fit math
│   └── scoring.py         # Track gate & 2-axis matching/explanation engine
├── catalog/
│   └── builtin_data.py    # Curated 14 countries, 12 subjects, 12 activities, 20 majors, 33 institutions
├── services/              # External FX/directory/country clients & TTL cache enrichment
├── api/                   # FastAPI REST endpoints
└── static/                # Zero-build accessible SPA (HTML5, CSS3, ES6 modules)
```

## Setup (Windows PowerShell)

```powershell
git clone <your-repo-url>
cd university_finder
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `UF_OFFLINE_MODE` | `false` | Set to `1`/`true` to skip external HTTP calls and serve built-in catalog data |
| `UF_HTTP_TIMEOUT_SECONDS` | `3.0` | Timeout in seconds for external enrichment HTTP requests |
| `UF_FX_CACHE_TTL_SECONDS` | `21600` | In-memory cache TTL (6h) for FX rates |
| `UF_COUNTRY_CACHE_TTL_SECONDS` | `86400` | In-memory cache TTL (24h) for country indicator data |
| `UF_DIRECTORY_CACHE_TTL_SECONDS` | `86400` | In-memory cache TTL (24h) for university directory lookups |
| `UF_CIRCUIT_BREAKER_THRESHOLD` | `2` | Consecutive failures before tripping the session circuit breaker |
| `UF_CIRCUIT_BREAKER_COOLDOWN_SECONDS` | `300` | Cooldown window before retrying a tripped provider |
| `UF_HOST` | `127.0.0.1` | Uvicorn bind host |
| `UF_PORT` | `8000` | Uvicorn bind port |

## Canonical Check, Test & Run Commands

```powershell
# Lint & formatting checks
.\.venv\Scripts\python.exe -m ruff check src tests

# Strict type checking
.\.venv\Scripts\python.exe -m mypy src tests

# Unit tests
.\.venv\Scripts\python.exe -m pytest tests/unit -v

# Full test suite
.\.venv\Scripts\python.exe -m pytest -v

# Run local server (after API/SPA milestones)
.\.venv\Scripts\python.exe -m uvicorn university_finder.main:app --host 127.0.0.1 --port 8000
```
