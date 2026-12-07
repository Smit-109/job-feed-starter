"""HTTP API serving the fresher job feed."""
from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)

app = FastAPI(title="Job Feed API", version="1.0.0")


@app.get("/")
def root():
    """Return service metadata and available endpoints."""
    return {"service": "job-feed-api", "endpoints": ["/jobs", "/health", "/docs"]}


@app.get("/health")
def health():
    """Return service health status."""
    return {"status": "ok", "total_raw_jobs": len(JOBS)}


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="Filter by city (aliases supported)"),
    q: str | None = Query(default=None, description="Case-insensitive substring in job title"),
    fresher_only: bool = Query(default=True, description="Only include jobs accepting <= 1 year"),
):
    """Return matching jobs sorted newest first."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
