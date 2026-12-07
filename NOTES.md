# Notes

- **What broke:** `normalize_city` missed aliases on mixed/upper case; `min_years` picked `nums[-1]` (max instead of min, dropping `0-2 yrs` and `1-3 years`); `dedupe` used case-sensitive keys and ignored tracking params.
- **What changed:** Updated `normalize_city` to normalize whitespace and lowercase alias lookup, `min_years` to return `min(...)`, and `dedupe` to compare lowercased `(company, title, normalized_city)` plus URLs stripped of tracking params (`utm_*`, `ref`, etc.).
- **Added (Backend track):** Added `search(jobs, city=None, role_contains=None, fresher_only=True)` to `jobfeed/feed.py` (newest first) and served `GET /jobs` via FastAPI in `app.py`, with `pytest.ini`, `requirements.txt`, `vercel.json`, and `tests/test_search_and_api.py`.
- **Threw away / skipped:** Chose Backend track over Frontend track; left `tests/test_feed.py` untouched and dropped duplicate entries during `dedupe`.
