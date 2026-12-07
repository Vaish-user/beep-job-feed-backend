# Notes

- **What broke:** `normalize_city` missed mixed-case aliases (`CITY_ALIASES` keys are lowercase); `min_years` used `nums[-1]` (highest instead of lowest), dropping `"0-2 yrs"` and `"1-3 years"` posts; `dedupe` was case-sensitive and ignored city aliases.
- **What changed:** Fixed `normalize_city`, `min_years`, and `dedupe` in `jobfeed/feed.py`, added `search(...)` sorted newest first by `posted_on`, created `jobfeed/api.py` (`GET /jobs`, `/docs`), added `tests/test_search.py`, `requirements.txt`, `.gitignore`, and updated `README.md`.
- **What was discarded:** Skipped databases, auth, custom frameworks, and `httpx2` so dependencies stay minimal and compatible with Python 3.12+.
- **Limitations:** `data/jobs.json` is read per request (suitable for 325 rows, not large datasets); `TestClient` emits a Starlette deprecation warning with `httpx`; external hidden tests and the Frontend track were not run/built.
