# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `jobfeed/api.py` exposes it over HTTP with FastAPI.

## Setup

```bash
pip install -r requirements.txt
```

## Run tests

```bash
python -m pytest -q
```

## Start the API

Run from the repository root:

```bash
uvicorn jobfeed.api:app --reload
```

Endpoints:
- `GET /jobs` (optional query params: `city`, `q`, `fresher_only`, default `fresher_only=true`)
- `GET /docs` (interactive Swagger UI)

Example:

```bash
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
```

## Live Deployment

Hosted on Render free tier (initial requests after inactivity may experience cold-start delays of ~30–60 seconds):

- Base URL: https://beep-job-feed-backend-zr79.onrender.com
- Swagger documentation: https://beep-job-feed-backend-zr79.onrender.com/docs
- Fresher feed: https://beep-job-feed-backend-zr79.onrender.com/jobs
- Example combined search: https://beep-job-feed-backend-zr79.onrender.com/jobs?city=Pune&q=analyst
