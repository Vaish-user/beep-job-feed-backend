"""HTTP API exposing the fresher job feed."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(title="Job Feed API", docs_url="/docs")


@app.get("/", include_in_schema=False)
def root():
    """Redirect root requests to interactive API documentation."""
    return RedirectResponse(url="/docs")


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = None,
    q: Optional[str] = None,
    fresher_only: bool = True,
):
    """Return matching jobs sorted newest first."""
    jobs = load(DATA_PATH)
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
