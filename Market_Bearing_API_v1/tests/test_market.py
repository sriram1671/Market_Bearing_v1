import os

os.environ["SNOWFLAKE_MODE"] = "mock"
os.environ["APP_ENV"] = "local"

from fastapi.testclient import TestClient

from app.core.config import get_settings

get_settings.cache_clear()

from app.core.exceptions import QueryRejected  # noqa: E402
from app.main import create_app  # noqa: E402
from app.repositories.sql_guard import assert_readonly_select  # noqa: E402

client = TestClient(create_app())


def test_health_is_mock() -> None:
    body = client.get("/api/v1/health").json()
    assert body["status"] == "ok"
    assert body["snowflake_mode"] == "mock"


def test_guard_rejects_information_schema() -> None:
    try:
        assert_readonly_select("SELECT TABLE_NAME FROM MANPOWER_REVELIO_PROD.INFORMATION_SCHEMA.TABLES")
    except QueryRejected:
        return
    raise AssertionError("information schema was allowed")


def test_guard_rejects_writes() -> None:
    assert "SELECT" in assert_readonly_select("SELECT 1")
    try:
        assert_readonly_select("DROP TABLE positions")
    except QueryRejected:
        return
    raise AssertionError("write was allowed")


def test_role_match_uses_skill_percents() -> None:
    response = client.post("/api/v1/market/roles/match", json={"skills": ["Data Analysis", "SQL", "Data Visualization", "Project Management"]})
    assert response.status_code == 200
    roles = response.json()["roles"]
    analyst = next(role for role in roles if role["id"] == "data-analyst")
    percents = {skill["name"]: skill["percent"] for skill in analyst["skills"]}
    assert percents["Data Analysis"] == 100
    assert percents["SQL"] == 60
    assert percents["Data Visualization"] == 85


def test_rates_match_the_chicago_mock_and_include_sql() -> None:
    response = client.post("/api/v1/market/rates", json={
        "role_id": "data-analyst",
        "focus_location_id": "chicago",
        "seniority": "all",
        "locations": [{
            "id": "chicago",
            "name": "Chicago",
            "level": "metro",
            "country": "United States",
            "state": "Illinois",
            "metro": "chicago metropolitan area",
            "iso": "US",
            "city_token": "Chicago",
        }],
    })
    assert response.status_code == 200
    body = response.json()
    assert body["focus"]["hourly_rate"] == 43.82
    assert body["focus"]["supply"] == 5810
    assert body["focus"]["demand"] == 963
    assert body["bands"][2]["level"] == "Associate"
    sql = "\n".join(body["evidence"]["sql"])
    assert "SALARY / 2080" in sql
    assert "WEIGHT_V3_2" in sql
    assert "REMOVE_DATE IS NULL" in sql
    assert "DATE '2025-01-01'" in sql
    assert "ROLE_V3_ID IN" in sql
    assert "REFTBL_JOB_TAXONOMY_V3_2" in sql
    assert body["evidence"]["data_source"] == "mock"


def test_compare_columns_match_the_mock() -> None:
    locations = [
        {"id": "chicago", "name": "Chicago", "level": "metro", "country": "United States", "state": "Illinois", "metro": "chicago metropolitan area", "iso": "US", "city_token": "Chicago"},
        {"id": "united-states", "name": "United States", "level": "country", "country": "United States", "iso": "US"},
        {"id": "canada", "name": "Canada", "level": "country", "country": "Canada", "iso": "CA"},
    ]
    response = client.post("/api/v1/market/compare", json={"role_id": "data-analyst", "locations": locations, "seniority": "Associate"})
    columns = response.json()["columns"]
    assert [column["hourly_rate"] for column in columns] == [43.82, 46.20, 36.50]
    assert columns[1]["subtitle"] == "National benchmark"
    assert columns[0]["supply"] == 5810


def test_rollup_lookup_does_not_scan_salaries() -> None:
    from app.schemas.market import LocationIn
    from app.services.market_sql import rollup_by_location, rollup_by_seniority

    chicago = LocationIn(
        id="chicago",
        name="Chicago",
        level="metro",
        country="United States",
        state="Illinois",
        metro="chicago metropolitan area",
        iso="US",
    )
    locations = rollup_by_location("MB_MARKET_RATES", "Data Analyst", [chicago], "all")
    bands = rollup_by_seniority("MB_MARKET_RATES", "Data Analyst", chicago)
    assert "PERCENTILE_CONT" not in locations
    assert "MB_MARKET_RATES" in locations
    assert "SENIORITY_BAND = 'All'" in locations
    assert "CHICAGO METROPOLITAN AREA" in locations
    assert "SENIORITY_BAND <> 'All'" in bands


def test_location_search_finds_chicago() -> None:
    body = client.get("/api/v1/market/locations", params={"q": "chicago"}).json()
    assert body["locations"][0]["name"] == "Chicago"
