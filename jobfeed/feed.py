"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            (j.get("company") or "").strip().lower(),
            (j.get("title") or "").strip().lower(),
            normalize_city(j.get("city") or "").lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean_feed(jobs, fresher_only=True):
    return [
        dict(j, city=normalize_city(j.get("city")))
        for j in dedupe(jobs)
        if not fresher_only or is_fresher(j)
    ]

def fresher_feed(jobs):
    return _clean_feed(jobs, fresher_only=True)

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter deduplicated jobs by fresher eligibility, city, and title, sorted newest first."""
    results = _clean_feed(jobs, fresher_only=fresher_only)
    if city and city.strip():
        target_city = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == target_city]
    if role_contains and role_contains.strip():
        query = role_contains.strip().lower()
        results = [j for j in results if query in (j.get("title") or "").lower()]
    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)
