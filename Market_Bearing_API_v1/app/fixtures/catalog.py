"""Sample catalog and the figures shown in the Market Bearings mockups."""

from __future__ import annotations

ROLES = [
    {"id": "data-analyst", "label": "Data Analyst", "onet": "Data Scientists", "family": "Associate · Data Analyst"},
    {"id": "bi-analyst", "label": "Business Intelligence Analyst", "onet": "Business Intelligence Analysts", "family": "Associate · Business Intelligence Analyst"},
    {"id": "data-engineer", "label": "Data Engineer", "onet": "Data Engineers", "family": "Associate · Data Engineer"},
    {"id": "research-analyst", "label": "Research Analyst", "onet": "Research Analysts", "family": "Associate · Research Analyst"},
    {"id": "data-scientist", "label": "Data Scientist", "onet": "Data Scientists", "family": "Associate · Data Scientist"},
    {"id": "analytics-manager", "label": "Analytics Manager", "onet": "Computer and Information Systems Managers", "family": "Senior · Analytics Manager"},
]

SKILLS = [
    "Data Analysis",
    "SQL",
    "Data Visualization",
    "Project Management",
    "Cybersecurity",
    "Python",
    "Tableau",
    "Statistics",
    "Machine Learning",
    "Excel",
]

ROLE_SKILLS: dict[str, list[tuple[str, int]]] = {
    "data-analyst": [
        ("Data Analysis", 100),
        ("SQL", 60),
        ("Data Visualization", 85),
        ("Project Management", 40),
        ("Cybersecurity", 22),
        ("Python", 55),
        ("Tableau", 70),
        ("Statistics", 64),
        ("Excel", 80),
        ("Machine Learning", 25),
    ],
    "bi-analyst": [
        ("Data Analysis", 100),
        ("SQL", 40),
        ("Data Visualization", 80),
        ("Project Management", 65),
        ("Cybersecurity", 18),
        ("Python", 35),
        ("Tableau", 88),
        ("Statistics", 50),
        ("Excel", 72),
        ("Machine Learning", 20),
    ],
    "data-engineer": [
        ("SQL", 90),
        ("Data Analysis", 40),
        ("Python", 78),
        ("Data Visualization", 30),
        ("Project Management", 28),
        ("Cybersecurity", 35),
        ("Machine Learning", 32),
    ],
    "research-analyst": [
        ("Data Analysis", 90),
        ("Data Visualization", 75),
        ("Project Management", 40),
        ("SQL", 45),
        ("Statistics", 80),
        ("Excel", 70),
    ],
    "data-scientist": [
        ("Machine Learning", 92),
        ("Python", 90),
        ("Data Analysis", 85),
        ("SQL", 70),
        ("Statistics", 88),
        ("Data Visualization", 60),
    ],
    "analytics-manager": [
        ("Project Management", 90),
        ("Data Analysis", 70),
        ("Data Visualization", 55),
        ("SQL", 40),
        ("Excel", 60),
    ],
}

SCALE = {
    "data-analyst": 1.0,
    "bi-analyst": 1.08,
    "data-engineer": 1.22,
    "research-analyst": 0.94,
    "data-scientist": 1.31,
    "analytics-manager": 1.46,
}

SENIORITY = ["Entry", "Junior", "Associate", "Senior", "Director"]
SENIORITY_CODES = {"Entry": 1, "Junior": 2, "Associate": 3, "Senior": 4, "Director": 5}

# Exact Chicago / United States / Canada figures from the comparison mock, for Data Analyst.
FOCUS = {
    "chicago": {"hourly": 43.82, "low": 37.73, "high": 49.34, "supply": 5810, "demand": 963, "kind": "Metro · United States"},
    "united-states": {"hourly": 46.20, "low": 39.50, "high": 52.80, "supply": 43800, "demand": 9200, "kind": "National benchmark"},
    "canada": {"hourly": 36.50, "low": 31.20, "high": 42.10, "supply": 14200, "demand": 2100, "kind": "National benchmark"},
    "dallas": {"hourly": 41.10, "low": 35.40, "high": 46.80, "supply": 4200, "demand": 610, "kind": "Metro · United States"},
    "toronto": {"hourly": 39.40, "low": 33.10, "high": 45.20, "supply": 5100, "demand": 740, "kind": "Metro · Canada"},
    "phoenix": {"hourly": 40.25, "low": 34.80, "high": 46.10, "supply": 3600, "demand": 520, "kind": "Metro · United States"},
    "atlanta": {"hourly": 40.90, "low": 35.20, "high": 46.40, "supply": 3900, "demand": 580, "kind": "Metro · United States"},
    "new-york": {"hourly": 52.40, "low": 44.10, "high": 61.20, "supply": 9200, "demand": 1400, "kind": "Metro · United States"},
    "los-angeles": {"hourly": 49.80, "low": 42.20, "high": 57.60, "supply": 8100, "demand": 1210, "kind": "Metro · United States"},
}

BANDS = {
    "Entry": {"median": 33.13, "low": 29.40, "high": 36.74, "supply": 92, "demand": 28},
    "Junior": {"median": 37.53, "low": 33.10, "high": 42.54, "supply": 78, "demand": 8},
    "Associate": {"median": 43.82, "low": 39.10, "high": 49.34, "supply": 18, "demand": 6},
    "Senior": {"median": 48.40, "low": 44.20, "high": 55.85, "supply": 32, "demand": 8},
    "Director": {"median": 61.20, "low": 54.00, "high": 72.40, "supply": 22, "demand": 4},
}

TOP_LOCATIONS = [
    {"id": "dallas", "name": "Dallas", "region": "Texas, United States", "rate": 19.99, "ratio": "03 / 00", "supply": 3200},
    {"id": "atlanta", "name": "Atlanta", "region": "Georgia, United States", "rate": 21.00, "ratio": "05 / 01", "supply": 4100},
    {"id": "phoenix", "name": "Phoenix", "region": "Arizona, United States", "rate": 25.99, "ratio": "05 / 01", "supply": 2800},
    {"id": "columbus", "name": "Columbus", "region": "Ohio, United States", "rate": 27.40, "ratio": "04 / 01", "supply": 1900},
    {"id": "san-antonio", "name": "San Antonio", "region": "Texas, United States", "rate": 29.10, "ratio": "03 / 01", "supply": 1600},
    {"id": "chicago", "name": "Chicago", "region": "Illinois, United States", "rate": 43.82, "ratio": "06 / 01", "supply": 5810},
    {"id": "toronto", "name": "Toronto", "region": "Ontario, Canada", "rate": 39.40, "ratio": "05 / 01", "supply": 5100},
    {"id": "new-york", "name": "New York", "region": "New York, United States", "rate": 52.40, "ratio": "09 / 01", "supply": 9200},
]

MAP_POINTS = [
    {"id": "san-francisco", "name": "San Francisco", "region": "California, United States", "rate": 115, "lat": 37.77, "lon": -122.42},
    {"id": "berlin", "name": "Berlin", "region": "Germany", "rate": 82, "lat": 52.52, "lon": 13.40},
    {"id": "london", "name": "London", "region": "United Kingdom", "rate": 91, "lat": 51.51, "lon": -0.13},
    {"id": "toronto", "name": "Toronto", "region": "Ontario, Canada", "rate": 78, "lat": 43.65, "lon": -79.38},
    {"id": "paris", "name": "Paris", "region": "France", "rate": 79, "lat": 48.86, "lon": 2.35},
    {"id": "warsaw", "name": "Warsaw", "region": "Poland", "rate": 57, "lat": 52.23, "lon": 21.01},
    {"id": "dubai", "name": "Dubai", "region": "United Arab Emirates", "rate": 43, "lat": 25.20, "lon": 55.27},
    {"id": "mumbai", "name": "Mumbai", "region": "India", "rate": 69, "lat": 19.08, "lon": 72.88},
    {"id": "cairo", "name": "Cairo", "region": "Egypt", "rate": 34, "lat": 30.04, "lon": 31.24},
    {"id": "dallas", "name": "Dallas", "region": "Texas, United States", "rate": 68, "lat": 32.78, "lon": -96.80},
    {"id": "atlanta", "name": "Atlanta", "region": "Georgia, United States", "rate": 72, "lat": 33.75, "lon": -84.39},
    {"id": "phoenix", "name": "Phoenix", "region": "Arizona, United States", "rate": 62, "lat": 33.45, "lon": -112.07, "highlight": True},
    {"id": "mexico-city", "name": "Mexico City", "region": "Mexico", "rate": 41, "lat": 19.43, "lon": -99.13},
    {"id": "bogota", "name": "Bogotá", "region": "Colombia", "rate": 36, "lat": 4.71, "lon": -74.07},
    {"id": "lagos", "name": "Lagos", "region": "Nigeria", "rate": 32, "lat": 6.52, "lon": 3.38},
    {"id": "sao-paulo", "name": "São Paulo", "region": "Brazil", "rate": 45, "lat": -23.55, "lon": -46.63},
    {"id": "cape-town", "name": "Cape Town", "region": "South Africa", "rate": 46, "lat": -33.92, "lon": 18.42},
    {"id": "nairobi", "name": "Nairobi", "region": "Kenya", "rate": 39, "lat": -1.29, "lon": 36.82},
    {"id": "singapore", "name": "Singapore", "region": "Singapore", "rate": 84, "lat": 1.35, "lon": 103.82},
    {"id": "sydney", "name": "Sydney", "region": "Australia", "rate": 86, "lat": -33.87, "lon": 151.21},
    {"id": "tokyo", "name": "Tokyo", "region": "Japan", "rate": 70, "lat": 35.68, "lon": 139.69},
    {"id": "seoul", "name": "Seoul", "region": "South Korea", "rate": 69, "lat": 37.57, "lon": 126.98},
    {"id": "shanghai", "name": "Shanghai", "region": "China", "rate": 59, "lat": 31.23, "lon": 121.47},
]

LOCATIONS = [
    {"id": "united-states", "name": "United States", "level": "country", "country": "United States", "state": None, "metro": None, "iso": "US", "city_token": None, "subtitle": "Country", "lat": 39.8, "lon": -98.6},
    {"id": "canada", "name": "Canada", "level": "country", "country": "Canada", "state": None, "metro": None, "iso": "CA", "city_token": None, "subtitle": "Country", "lat": 56.1, "lon": -106.3},
    {"id": "united-kingdom", "name": "United Kingdom", "level": "country", "country": "United Kingdom", "state": None, "metro": None, "iso": "GB", "city_token": None, "subtitle": "Country", "lat": 54.0, "lon": -2.5},
    {"id": "germany", "name": "Germany", "level": "country", "country": "Germany", "state": None, "metro": None, "iso": "DE", "city_token": None, "subtitle": "Country", "lat": 51.2, "lon": 10.4},
    {"id": "india", "name": "India", "level": "country", "country": "India", "state": None, "metro": None, "iso": "IN", "city_token": None, "subtitle": "Country", "lat": 22.0, "lon": 79.0},
    {"id": "illinois", "name": "Illinois", "level": "state", "country": "United States", "state": "Illinois", "metro": None, "iso": "US", "city_token": None, "subtitle": "State · United States", "lat": 40.0, "lon": -89.3},
    {"id": "texas", "name": "Texas", "level": "state", "country": "United States", "state": "Texas", "metro": None, "iso": "US", "city_token": None, "subtitle": "State · United States", "lat": 31.0, "lon": -99.0},
    {"id": "california", "name": "California", "level": "state", "country": "United States", "state": "California", "metro": None, "iso": "US", "city_token": None, "subtitle": "State · United States", "lat": 36.8, "lon": -119.4},
    {"id": "ontario", "name": "Ontario", "level": "state", "country": "Canada", "state": "Ontario", "metro": None, "iso": "CA", "city_token": None, "subtitle": "Province · Canada", "lat": 50.0, "lon": -85.0},
    {"id": "chicago", "name": "Chicago", "level": "metro", "country": "United States", "state": "Illinois", "metro": "chicago metropolitan area", "iso": "US", "city_token": "Chicago", "subtitle": "City · Illinois, United States", "lat": 41.88, "lon": -87.63},
    {"id": "dallas", "name": "Dallas", "level": "metro", "country": "United States", "state": "Texas", "metro": "dallas metropolitan area", "iso": "US", "city_token": "Dallas", "subtitle": "TX · United States", "lat": 32.78, "lon": -96.80},
    {"id": "toronto", "name": "Toronto", "level": "metro", "country": "Canada", "state": "Ontario", "metro": "toronto metropolitan area", "iso": "CA", "city_token": "Toronto", "subtitle": "ON · Canada", "lat": 43.65, "lon": -79.38},
    {"id": "phoenix", "name": "Phoenix", "level": "metro", "country": "United States", "state": "Arizona", "metro": "phoenix metropolitan area", "iso": "US", "city_token": "Phoenix", "subtitle": "AZ · United States", "lat": 33.45, "lon": -112.07},
    {"id": "atlanta", "name": "Atlanta", "level": "metro", "country": "United States", "state": "Georgia", "metro": "atlanta metropolitan area", "iso": "US", "city_token": "Atlanta", "subtitle": "GA · United States", "lat": 33.75, "lon": -84.39},
    {"id": "columbus", "name": "Columbus", "level": "metro", "country": "United States", "state": "Ohio", "metro": "columbus metropolitan area", "iso": "US", "city_token": "Columbus", "subtitle": "OH · United States", "lat": 39.96, "lon": -82.99},
    {"id": "new-york", "name": "New York", "level": "metro", "country": "United States", "state": "New York", "metro": "new york metropolitan area", "iso": "US", "city_token": "New York", "subtitle": "New York, United States", "lat": 40.71, "lon": -74.01},
    {"id": "los-angeles", "name": "Los Angeles", "level": "metro", "country": "United States", "state": "California", "metro": "los angeles metropolitan area", "iso": "US", "city_token": "Los Angeles", "subtitle": "California, United States", "lat": 34.05, "lon": -118.24},
    {"id": "san-francisco", "name": "San Francisco", "level": "metro", "country": "United States", "state": "California", "metro": "san francisco metropolitan area", "iso": "US", "city_token": "San Francisco", "subtitle": "CA · United States", "lat": 37.77, "lon": -122.42},
    {"id": "london", "name": "London", "level": "metro", "country": "United Kingdom", "state": "England", "metro": "london metropolitan area", "iso": "GB", "city_token": "London", "subtitle": "United Kingdom", "lat": 51.51, "lon": -0.13},
    {"id": "berlin", "name": "Berlin", "level": "metro", "country": "Germany", "state": "Berlin", "metro": "berlin metropolitan area", "iso": "DE", "city_token": "Berlin", "subtitle": "Germany", "lat": 52.52, "lon": 13.40},
]

DEFINITIONS = {
    "hourly_rate": "Hourly rate is the median modeled annual salary divided by 2,080. Only job spells that overlap 1 Jan 2025 through today are included.",
    "pay_range": "Pay range is the 25th to 75th percentile of that same hourly value, on the same 1 Jan 2025 through today window.",
    "talent_supply": "Talent supply is the sum of WEIGHT_V3_2 on those positions. A raw profile count is not used.",
    "market_demand": "Market demand counts postings in the latest snapshot whose POST_DATE is on or after 1 Jan 2025 and that are still open.",
}

CAVEATS = [
    "Salary and openings are limited to 1 Jan 2025 through the latest snapshot. Earlier spells and postings are excluded.",
    "Salary is Revelio's modeled annual amount in USD, not a payslip.",
    "A role is every leaf ROLE_V3_ID under the selected ROLE_K1500_V3 label on REFTBL_JOB_TAXONOMY_V3_2. Positions and postings do not store the k1500 label.",
    "Supply is a weighted headcount. Demand is open postings from the latest weekly snapshot only.",
    "Metro demand matches the city token and state on the posting. Postings have no metro column, and the location mapper is not joined.",
    "Seniority labels map Revelio codes 1 to 5 as Entry, Junior, Associate, Senior, and Director. Codes 6 and 7 fold into Director.",
]


def role_by_id(role_id: str) -> dict | None:
    return next((role for role in ROLES if role["id"] == role_id), None)


def search_roles(query: str) -> list[dict]:
    text = query.strip().lower()
    rows = ROLES if not text else [role for role in ROLES if text in role["label"].lower() or text in role["onet"].lower()]
    return [{"id": role["id"], "label": role["label"], "onet": role["onet"]} for role in rows]


def search_skills(query: str) -> list[dict]:
    text = query.strip().lower()
    names = SKILLS if not text else [skill for skill in SKILLS if text in skill.lower()]
    return [{"name": name} for name in names]


def search_locations(query: str) -> list[dict]:
    text = query.strip().lower()
    rows = LOCATIONS
    if text:
        rows = [
            loc for loc in LOCATIONS
            if text in loc["name"].lower() or text in loc["country"].lower() or text in (loc["state"] or "").lower()
        ]
    return [_public_location(loc) for loc in rows[:12]]


def _public_location(loc: dict) -> dict:
    return {
        "id": loc["id"],
        "name": loc["name"],
        "level": loc["level"],
        "country": loc["country"],
        "state": loc["state"],
        "metro": loc["metro"],
        "iso": loc["iso"],
        "city_token": loc["city_token"],
        "subtitle": loc["subtitle"],
        "lat": loc["lat"],
        "lon": loc["lon"],
    }


def location_by_id(location_id: str) -> dict | None:
    found = next((loc for loc in LOCATIONS if loc["id"] == location_id), None)
    return _public_location(found) if found else None
