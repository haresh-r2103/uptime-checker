"""Uptime Checker — application entrypoint.

Module 1: skeleton only. Serves a health endpoint and the static frontend.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(
    title="Uptime Checker",
    description="Submit a URL, see whether it responds, and review the check history.",
    version="0.1.0",
)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Liveness probe used by Render and by the frontend to confirm the API is up."""
    return {"status": "ok", "service": "uptime-checker", "version": app.version}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Serve the single-page frontend."""
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
