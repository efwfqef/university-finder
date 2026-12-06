"""FastAPI application entry point for University Finder."""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from university_finder.api import router as api_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

app = FastAPI(
    title="University Finder",
    description="Global post-9th & post-11th university, college, and major finder",
    version="0.1.0",
)

app.include_router(api_router)

# Mount static SPA files
_static_dir = Path(__file__).parent / "static"
if _static_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(_static_dir), html=True), name="static")


def main() -> None:
    """Run the development server."""
    import uvicorn

    from university_finder.config import get_settings

    settings = get_settings()
    uvicorn.run(
        "university_finder.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    main()
