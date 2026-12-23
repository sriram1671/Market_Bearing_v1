"""Named read-only templates. The API fills these. A model does not write them."""

from app.fixtures.catalog import SENIORITY_CODES
from app.schemas.market import LocationIn

PERIOD_START = "2025-01-01"

_SENIORITY = """
CASE
  WHEN SENIORITY <= 1 THEN 'Entry'
  WHEN SENIORITY = 2 THEN 'Junior'
  WHEN SENIORITY = 3 THEN 'Associate'
  WHEN SENIORITY = 4 THEN 'Senior'
  ELSE 'Director'
END
""".strip()

# A position counts when the job spell overlaps 1 Jan 2025 through today.
_POSITION_WINDOW = f"""
COALESCE(IS_BAD_USER, FALSE) = FALSE
AND (STARTDATE IS NULL OR STARTDATE <= CURRENT_DATE())
AND (ENDDATE IS NULL OR ENDDATE >= DATE '{PERIOD_START}')
""".strip()

# POST_DATE and REMOVE_DATE are text. Openings are still-open postings dated in the window.
_POSTING_WINDOW = f"""
TRY_TO_DATE(POST_DATE) >= DATE '{PERIOD_START}'
AND TRY_TO_DATE(POST_DATE) <= CURRENT_DATE()
AND (REMOVE_DATE IS NULL OR TRIM(REMOVE_DATE) = '')
""".strip()


def _quote(value: str) -> str:
    return value.replace("'", "''").strip()[:80]


def role_predicate(role_id: str, role_label: str, taxonomy: str) -> str:
    """Fact tables store ROLE_V3_ID. ROLE_K1500_V3 exists only on the taxonomy."""
    if role_id.isdigit():
        return f"ROLE_V3_ID = {int(role_id)}"
    label = _quote(role_label).upper()
    return (
        "ROLE_V3_ID IN ("
        f"SELECT ROLE_V3_ID FROM {taxonomy} "
        f"WHERE UPPER(ROLE_K1500_V3) = '{label}')"
    )


def _position_geo(loc: LocationIn) -> str:
    # Revelio stores country and ISO in lowercase. Compare with UPPER on both sides.
    if loc.level == "country":
        parts = []
        if loc.iso:
            parts.append(f"UPPER(ISO_CODE_2) = '{_quote(loc.iso).upper()}'")
        if loc.country:
            parts.append(f"UPPER(COUNTRY) = '{_quote(loc.country).upper()}'")
        return "(" + " OR ".join(parts or ["1 = 0"]) + ")"
    if loc.level == "state" and loc.state:
        country = f"UPPER(ISO_CODE_2) = '{_quote(loc.iso).upper()}' AND " if loc.iso else ""
        return f"({country}UPPER(STATE) = '{_quote(loc.state).upper()}')"
    metro = loc.metro or loc.name
    state = f" AND UPPER(STATE) = '{_quote(loc.state).upper()}'" if loc.state else ""
    return f"(UPPER(METRO_AREA) = '{_quote(metro).upper()}'{state})"


def _posting_geo(loc: LocationIn) -> str:
    if loc.level == "country":
        parts = []
        if loc.iso:
            parts.append(f"UPPER(ISO_CODE_2) = '{_quote(loc.iso).upper()}'")
        if loc.country:
            parts.append(f"UPPER(COUNTRY) = '{_quote(loc.country).upper()}'")
        return "(" + " OR ".join(parts or ["1 = 0"]) + ")"
    if loc.level == "state" and loc.state:
        country = f"UPPER(ISO_CODE_2) = '{_quote(loc.iso).upper()}' AND " if loc.iso else ""
        return f"({country}UPPER(STATE) = '{_quote(loc.state).upper()}')"
    token = loc.city_token or loc.name
    state = f" AND UPPER(STATE) = '{_quote(loc.state).upper()}'" if loc.state else ""
    return f"(UPPER(LOCATION_RAW) LIKE '%{_quote(token).upper()}%'{state})"


def _seniority_filter(seniority: str) -> str:
    if seniority.lower() in ("", "all"):
        return ""
    code = SENIORITY_CODES.get(seniority)
    if code is None:
        return ""
    if code >= 5:
        return f" AND SENIORITY >= {code}"
    return f" AND SENIORITY = {code}"


def positions_by_location(table: str, role_sql: str, locations: list[LocationIn], seniority: str) -> str:
    geos = " OR ".join(_position_geo(loc) for loc in locations) or "1 = 0"
    keys = "\n      ".join(
        f"WHEN {_position_geo(loc)} THEN '{_quote(loc.id)}'" for loc in locations
    )
    return f"""
SELECT location_key,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY hourly) AS hourly_median,
       PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY hourly) AS hourly_p25,
       PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY hourly) AS hourly_p75,
       SUM(weight) AS supply
FROM (
  SELECT CASE
      {keys}
    END AS location_key,
    SALARY / 2080 AS hourly,
    WEIGHT_V3_2 AS weight
  FROM {table}
  WHERE SALARY IS NOT NULL
    AND {role_sql}
    AND {_POSITION_WINDOW}
    {_seniority_filter(seniority)}
    AND ({geos})
) positions
WHERE location_key IS NOT NULL
GROUP BY location_key
LIMIT 50
""".strip()


def positions_by_seniority(table: str, role_sql: str, location: LocationIn) -> str:
    return f"""
SELECT {_SENIORITY} AS seniority_band,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY SALARY / 2080) AS hourly_median,
       PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY SALARY / 2080) AS hourly_p25,
       PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY SALARY / 2080) AS hourly_p75,
       SUM(WEIGHT_V3_2) AS supply
FROM {table}
WHERE SALARY IS NOT NULL
  AND {role_sql}
  AND {_POSITION_WINDOW}
  AND {_position_geo(location)}
GROUP BY seniority_band
LIMIT 10
""".strip()


def postings_by_location(table: str, role_sql: str, locations: list[LocationIn], seniority: str) -> str:
    geos = " OR ".join(_posting_geo(loc) for loc in locations) or "1 = 0"
    keys = "\n      ".join(
        f"WHEN {_posting_geo(loc)} THEN '{_quote(loc.id)}'" for loc in locations
    )
    return f"""
SELECT location_key, COUNT(DISTINCT JOB_ID) AS demand
FROM (
  SELECT CASE
      {keys}
    END AS location_key,
    JOB_ID
  FROM {table}
  WHERE {role_sql}
    AND {_POSTING_WINDOW}
    {_seniority_filter(seniority)}
    AND ({geos})
) postings
WHERE location_key IS NOT NULL
GROUP BY location_key
LIMIT 50
""".strip()


def postings_by_seniority(table: str, role_sql: str, location: LocationIn) -> str:
    return f"""
SELECT {_SENIORITY} AS seniority_band,
       COUNT(DISTINCT JOB_ID) AS demand
FROM {table}
WHERE {role_sql}
  AND {_POSTING_WINDOW}
  AND {_posting_geo(location)}
GROUP BY seniority_band
LIMIT 10
""".strip()


def role_search_sql(table: str, query: str) -> str:
    text = _quote(query).upper()
    like = f"AND UPPER(ROLE_K1500_V3) LIKE '%{text}%'" if text else ""
    return f"""
SELECT ROLE_K1500_V3 AS ROLE_LABEL, COUNT(DISTINCT ROLE_V3_ID) AS LEAF_COUNT
FROM {table}
WHERE ROLE_K1500_V3 IS NOT NULL
  {like}
GROUP BY ROLE_K1500_V3
ORDER BY ROLE_K1500_V3
LIMIT 20
""".strip()


def _geo_key(loc: LocationIn) -> tuple[str, str]:
    """Must match GEO_LEVEL / GEO_KEY written by sql/mb_market_rates.sql."""
    if loc.level == "country":
        return "country", _quote(loc.iso or "").upper()
    if loc.level == "state":
        return "state", f"{_quote(loc.iso or '').upper()}|{_quote(loc.state or '').upper()}"
    return "metro", _quote(loc.metro or loc.name).upper()


def _band_name(seniority: str) -> str:
    if seniority.lower() in ("", "all"):
        return "All"
    return seniority


def rollup_by_location(table: str, role_label: str, locations: list[LocationIn], seniority: str) -> str:
    """Point lookup. Percentiles were computed when the serving table was refreshed."""
    pairs = [_geo_key(loc) for loc in locations]
    geos = " OR ".join(f"(GEO_LEVEL = '{level}' AND GEO_KEY = '{key}')" for level, key in pairs) or "1 = 0"
    keys = "\n      ".join(
        f"WHEN GEO_LEVEL = '{level}' AND GEO_KEY = '{key}' THEN '{_quote(loc.id)}'"
        for loc, (level, key) in zip(locations, pairs)
    )
    return f"""
SELECT location_key,
       HOURLY_MEDIAN,
       HOURLY_P25,
       HOURLY_P75,
       SUPPLY,
       DEMAND
FROM (
  SELECT CASE
      {keys}
    END AS location_key,
    HOURLY_MEDIAN,
    HOURLY_P25,
    HOURLY_P75,
    SUPPLY,
    DEMAND
  FROM {table}
  WHERE ROLE_LABEL = '{_quote(role_label).upper()}'
    AND SENIORITY_BAND = '{_quote(_band_name(seniority))}'
    AND ({geos})
) rates
WHERE location_key IS NOT NULL
LIMIT 50
""".strip()


def rollup_by_seniority(table: str, role_label: str, location: LocationIn) -> str:
    level, key = _geo_key(location)
    return f"""
SELECT SENIORITY_BAND,
       HOURLY_MEDIAN,
       HOURLY_P25,
       HOURLY_P75,
       SUPPLY,
       DEMAND
FROM {table}
WHERE ROLE_LABEL = '{_quote(role_label).upper()}'
  AND GEO_LEVEL = '{level}'
  AND GEO_KEY = '{key}'
  AND SENIORITY_BAND <> 'All'
LIMIT 10
""".strip()


def skill_search_sql(table: str, query: str) -> str:
    text = _quote(query).upper()
    like = f"AND UPPER(SKILL_MAPPED) LIKE '%{text}%'" if text else ""
    return f"""
SELECT SKILL_MAPPED
FROM {table}
WHERE SKILL_MAPPED IS NOT NULL
  {like}
ORDER BY SKILL_MAPPED
LIMIT 20
""".strip()
