from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import dedupe, is_fresher, load, min_years, normalize_city, search


def test_normalize_city_all_aliases_and_whitespace():
    assert normalize_city("  Gurgaon ") == "Gurugram"
    assert normalize_city("DELHI") == "New Delhi"
    assert normalize_city("navi mumbai") == "Mumbai"
    assert normalize_city("  new   delhi ") == "New Delhi"


def test_min_years_and_is_fresher_edge_cases():
    assert min_years("Fresher") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("0 to 1 year") == 0
    assert min_years("") is None
    assert is_fresher({"experience": "0-2 yrs"}) is True
    assert is_fresher({"experience": "1-3 years"}) is True
    assert is_fresher({"experience": "2+ years"}) is False


def test_dedupe_aliases_urls_and_meaningful_query_params():
    a = {"company": "Acme", "title": "Analyst", "city": "Bangalore", "url": "https://x/1"}
    b = {"company": "acme", "title": "analyst", "city": "Bengaluru", "url": "https://x/2"}
    assert len(dedupe([a, b])) == 1

    c = {"company": "Acme", "title": "Backend", "city": "Pune", "url": "https://x/job?id=1"}
    d = {"company": "Acme", "title": "Frontend", "city": "Pune", "url": "https://x/job?id=2"}
    assert len(dedupe([c, d])) == 2

    e = {"company": "Beta", "title": "QA", "city": "Pune"}
    f = {"company": "beta", "title": "qa", "city": "PUNE"}
    assert len(dedupe([e, f])) == 1


def test_search_filters_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="bangalore", role_contains="developer")
    assert len(results) > 0
    assert all(j["city"] == "Bengaluru" for j in results)
    assert all("developer" in j["title"].lower() for j in results)
    assert all(is_fresher(j) for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)

    all_exp = search(jobs, city="Pune", role_contains="analyst", fresher_only=False)
    assert len(all_exp) >= len(search(jobs, city="Pune", role_contains="analyst", fresher_only=True))


def test_api_get_jobs_endpoint():
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["total_raw_jobs"] == 325

    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert all(j["city"] == "Pune" for j in data)
    assert all("analyst" in j["title"].lower() for j in data)
    assert all(is_fresher(j) for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)

    all_resp = client.get("/jobs", params={"city": "delhi", "fresher_only": "false"})
    assert all_resp.status_code == 200
    all_data = all_resp.json()
    assert all(j["city"] == "New Delhi" for j in all_data)
    assert any(not is_fresher(j) for j in all_data)
