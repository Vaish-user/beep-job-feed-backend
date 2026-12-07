from copy import deepcopy

from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher, normalize_city, search


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://example.com/1",
    },
    {
        "id": "2",
        "title": "DATA ANALYST",
        "company": "Acme Labs",
        "city": "Bengaluru",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-12",
        "url": "https://example.com/1?utm_source=feed",
    },
    {
        "id": "3",
        "title": "Backend Engineer",
        "company": "Quanta AI",
        "city": "PUNE",
        "experience": "1-3 years",
        "posted_on": "2026-11-20",
        "url": "https://example.com/3",
    },
    {
        "id": "4",
        "title": "Senior Data Analyst",
        "company": "Orbit Retail",
        "city": "Pune",
        "experience": "3-5 years",
        "posted_on": "2026-11-25",
        "url": "https://example.com/4",
    },
    {
        "id": "5",
        "title": "Business Analyst",
        "company": "Kite Finance",
        "city": "delhi",
        "experience": "Fresher",
        "posted_on": "2026-11-18",
        "url": "https://example.com/5",
    },
]


def test_search_defaults_to_fresher_only_and_newest_first():
    results = search(SAMPLE_JOBS)
    assert [j["id"] for j in results] == ["3", "5", "1"]
    assert all(is_fresher(j) for j in results)


def test_search_city_aliases_and_case_insensitive():
    for query in ("bangalore", "Bangalore", "Bengaluru"):
        results = search(SAMPLE_JOBS, city=query)
        assert [j["id"] for j in results] == ["1"]
        assert results[0]["city"] == "Bengaluru"

    delhi_results = search(SAMPLE_JOBS, city="NEW DELHI")
    assert [j["id"] for j in delhi_results] == ["5"]
    assert delhi_results[0]["city"] == "New Delhi"


def test_search_partial_title_matching():
    results = search(SAMPLE_JOBS, role_contains="analyst")
    assert [j["id"] for j in results] == ["5", "1"]


def test_search_combined_city_and_role():
    results = search(SAMPLE_JOBS, city="Pune", role_contains="backend")
    assert [j["id"] for j in results] == ["3"]


def test_search_fresher_only_false_includes_senior_roles():
    results = search(SAMPLE_JOBS, city="pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in results] == ["4"]
    assert results[0]["city"] == "Pune"


def test_search_dedupe_keeps_first_occurrence_across_aliases_and_case():
    results = search(SAMPLE_JOBS, fresher_only=False)
    ids = [j["id"] for j in results]
    assert "1" in ids
    assert "2" not in ids


def test_search_empty_results_and_missing_optional_fields():
    assert search([]) == []
    assert search(SAMPLE_JOBS, city="Chennai") == []
    assert search(SAMPLE_JOBS, role_contains="DevOps") == []

    sparse = [
        {"company": "Beta", "title": "QA Intern", "city": "gurgaon", "experience": "Internship"},
        {"company": "Beta", "title": "QA Lead", "city": "Gurugram"},
    ]
    results = search(sparse)
    assert len(results) == 1
    assert results[0]["city"] == "Gurugram"


def test_search_does_not_mutate_input():
    original = deepcopy(SAMPLE_JOBS)
    snapshot = deepcopy(SAMPLE_JOBS)
    _ = search(original, fresher_only=False)
    assert original == snapshot


def test_api_get_jobs_and_docs():
    client = TestClient(app)

    res = client.get("/jobs")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) > 0
    dates = [item["posted_on"] for item in data]
    assert dates == sorted(dates, reverse=True)
    assert all(is_fresher(item) for item in data)

    filtered = client.get("/jobs", params={"city": "bangalore", "q": "analyst"})
    assert filtered.status_code == 200
    filtered_data = filtered.json()
    assert all(normalize_city(item["city"]) == "Bengaluru" for item in filtered_data)
    assert all("analyst" in item["title"].lower() for item in filtered_data)

    all_exp = client.get("/jobs", params={"city": "Pune", "fresher_only": False})
    assert all_exp.status_code == 200
    all_exp_data = all_exp.json()
    assert len(all_exp_data) >= len(client.get("/jobs", params={"city": "Pune"}).json())
    assert any(not is_fresher(item) for item in all_exp_data)

    docs = client.get("/docs")
    assert docs.status_code == 200
    assert "swagger-ui" in docs.text.lower()


def test_api_root_redirects_to_docs():
    client = TestClient(app)
    res = client.get("/", follow_redirects=False)
    assert res.status_code in (302, 307, 308)
    assert res.headers["location"] == "/docs"

    followed = client.get("/", follow_redirects=True)
    assert followed.status_code == 200
    assert "swagger-ui" in followed.text.lower()
