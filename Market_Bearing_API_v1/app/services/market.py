"""Shape Market Bearings responses. Mock mode returns the mockup figures and the SQL that live mode runs."""

from __future__ import annotations

import time
from typing import Any

from app.core.config import Settings
from app.core.exceptions import AppError, NotConfigured
from app.fixtures import catalog
from app.repositories.snowflake import LiveSnowflake
from app.schemas.market import LocationIn, RatesRequest
from app.services import market_sql


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


def _scale(role_id: str) -> float:
    return catalog.SCALE.get(role_id, 1.0)


def _metrics(role_id: str, location_id: str) -> dict[str, Any]:
    scale = _scale(role_id)
    base = catalog.FOCUS.get(location_id)
    if base is None:
        seed = sum(ord(char) for char in location_id) % 17
        base = {
            "hourly": 34 + seed,
            "low": 29 + seed * 0.7,
            "high": 41 + seed,
            "supply": 1800 + seed * 220,
            "demand": 240 + seed * 30,
            "kind": "Market",
        }
    return {
        "hourly_rate": _round(base["hourly"] * scale),
        "pay_low": _round(base["low"] * scale),
        "pay_high": _round(base["high"] * scale),
        "supply": int(round(base["supply"] * scale)),
        "demand": int(round(base["demand"] * scale)),
        "kind": base["kind"],
    }


def _band_for(role_id: str, seniority: str) -> dict[str, Any]:
    scale = _scale(role_id)
    raw = catalog.BANDS[seniority]
    return {
        "level": seniority,
        "median": _round(raw["median"] * scale),
        "low": _round(raw["low"] * scale),
        "high": _round(raw["high"] * scale),
        "supply": raw["supply"],
        "demand": raw["demand"],
    }


class MarketService:
    def __init__(self, settings: Settings, gateway: LiveSnowflake | None = None) -> None:
        self.settings = settings
        self.gateway = gateway

    def roles(self, query: str) -> dict[str, Any]:
        if not self.settings.use_mock and self.gateway is not None:
            table = self.gateway.qualified("REFTBL_JOB_TAXONOMY_V3_2")
            result = self.gateway.query(market_sql.role_search_sql(table, query))
            rows = [
                {"id": row.get("ROLE_LABEL"), "label": row.get("ROLE_LABEL"), "onet": row.get("ROLE_LABEL")}
                for row in result["rows"]
            ]
            return {"data_source": "snowflake", "roles": rows, "sql": result["sql"]}
        return {"data_source": "mock", "roles": catalog.search_roles(query), "sql": None}

    def skills(self, query: str) -> dict[str, Any]:
        if not self.settings.use_mock and self.gateway is not None:
            table = self.gateway.qualified("REFTBL_SKILL_TAXONOMY")
            result = self.gateway.query(market_sql.skill_search_sql(table, query))
            rows = [{"name": row.get("SKILL_MAPPED")} for row in result["rows"]]
            return {"data_source": "snowflake", "skills": rows, "sql": result["sql"]}
        return {"data_source": "mock", "skills": catalog.search_skills(query), "sql": None}

    def locations(self, query: str) -> dict[str, Any]:
        return {"data_source": "mock" if self.settings.use_mock else "catalog", "locations": catalog.search_locations(query)}

    def match_roles(self, skills: list[str]) -> dict[str, Any]:
        wanted = [skill.strip() for skill in skills if skill.strip()]
        ranked = []
        for role in catalog.ROLES:
            known = dict(catalog.ROLE_SKILLS.get(role["id"], []))
            if wanted:
                scored = [(skill, known.get(skill, 0)) for skill in wanted]
                score = sum(pct for _, pct in scored) / len(scored)
            else:
                scored = catalog.ROLE_SKILLS.get(role["id"], [])[:4]
                score = 0
            if wanted and score <= 0:
                continue
            ranked.append({
                "id": role["id"],
                "label": role["label"],
                "onet": role["onet"],
                "score": round(score),
                "skills": [{"name": name, "percent": pct} for name, pct in scored],
            })
        ranked.sort(key=lambda row: (-row["score"], row["label"]))
        return {
            "data_source": "mock",
            "roles": ranked,
            "definition": "Match percent is the share of that role's posting skills that use the selected skill. The request path reads a prepared rollup, not the 23 billion skill rows.",
        }

    def board(self, role_id: str, rank: str) -> dict[str, Any]:
        role = self._role(role_id)
        if not self.settings.use_mock:
            return self._live_board(role, rank)
        scale = _scale(role_id)
        rows = []
        for item in catalog.TOP_LOCATIONS:
            rows.append({
                **item,
                "rate": _round(item["rate"] * scale),
                "supply": int(item["supply"]),
            })
        if rank == "greatest_supply":
            rows.sort(key=lambda row: -row["supply"])
        elif rank == "lowest_rate":
            rows.sort(key=lambda row: row["rate"])
        points = []
        for point in catalog.MAP_POINTS:
            points.append({
                **point,
                "rate": int(round(point["rate"] * scale)),
                "role": role["label"],
                "seniority": "Associate",
                "lowest": bool(point.get("highlight")),
            })
        if rank == "lowest_rate":
            cheapest = min(points, key=lambda point: point["rate"])
            points = [{**point, "lowest": point["id"] == cheapest["id"]} for point in points]
        return {
            "role": {"id": role["id"], "label": role["label"], "family": role["family"]},
            "top_locations": rows[:5],
            "map_points": points,
            "evidence": self._evidence([], role, []),
        }

    def rates(self, body: RatesRequest) -> dict[str, Any]:
        role = self._role(body.role_id)
        locations = self._locations(body)
        focus = self._focus(body, locations)
        statements = self._statements(role, locations or [focus], focus, body.seniority)
        if not self.settings.use_mock:
            return self._live_rates(role, focus, locations, body.seniority, statements)
        metrics = _metrics(role["id"], focus["id"])
        if body.seniority.lower() not in ("", "all") and body.seniority in catalog.BANDS:
            band = _band_for(role["id"], body.seniority)
            metrics = {**metrics, "hourly_rate": band["median"], "pay_low": band["low"], "pay_high": band["high"]}
        bands = [_band_for(role["id"], level) for level in catalog.SENIORITY]
        chart_bands = [band for band in bands if band["level"] != "Director"]
        coverage = round(metrics["supply"] / metrics["demand"], 2) if metrics["demand"] else None
        return {
            "role": {"id": role["id"], "label": role["label"], "family": role["family"]},
            "focus": {**focus, **metrics, "seniority": body.seniority, "coverage": coverage},
            "bands": chart_bands,
            "talent": bands,
            "evidence": self._evidence(statements, role, locations),
        }

    def compare(self, body: RatesRequest) -> dict[str, Any]:
        role = self._role(body.role_id)
        locations = self._locations(body)
        if not locations:
            raise AppError("Select at least one location to compare")
        statements = self._statements(role, locations, locations[0], body.seniority)
        if not self.settings.use_mock:
            return self._live_compare(role, locations, body.seniority, statements)
        factor = 1.0
        if body.seniority in catalog.BANDS:
            factor = catalog.BANDS[body.seniority]["median"] / catalog.BANDS["Associate"]["median"]
        columns = []
        for loc in locations:
            metrics = _metrics(role["id"], loc["id"])
            metrics["hourly_rate"] = _round(metrics["hourly_rate"] * factor)
            metrics["pay_low"] = _round(metrics["pay_low"] * factor)
            metrics["pay_high"] = _round(metrics["pay_high"] * factor)
            subtitle = loc.get("kind") or metrics["kind"]
            if loc["level"] == "country":
                subtitle = "National benchmark"
            elif loc["level"] == "metro":
                subtitle = f"Metro · {loc['country']}"
            columns.append({
                "id": loc["id"],
                "name": loc["name"],
                "subtitle": subtitle,
                "level": loc["level"],
                "hourly_rate": metrics["hourly_rate"],
                "pay_low": metrics["pay_low"],
                "pay_high": metrics["pay_high"],
                "supply": metrics["supply"],
                "demand": metrics["demand"],
            })
        return {
            "role": {"id": role["id"], "label": role["label"], "family": role["family"]},
            "seniority": body.seniority,
            "columns": columns,
            "evidence": self._evidence(statements, role, locations),
        }

    def _role(self, role_id: str) -> dict[str, Any]:
        found = catalog.role_by_id(role_id)
        if found:
            return found
        label = role_id.strip()
        if not label:
            raise AppError("A role is required", status_code=404, code="not_found")
        return {"id": label, "label": label, "onet": "", "family": label}

    def _locations(self, body: RatesRequest) -> list[dict[str, Any]]:
        resolved = []
        for loc in body.locations:
            known = catalog.location_by_id(loc.id)
            if known:
                resolved.append(known)
            else:
                resolved.append(loc.model_dump())
        return resolved

    def _focus(self, body: RatesRequest, locations: list[dict[str, Any]]) -> dict[str, Any]:
        if body.focus_location_id:
            found = next((loc for loc in locations if loc["id"] == body.focus_location_id), None)
            if found:
                return found
            known = catalog.location_by_id(body.focus_location_id)
            if known:
                return known
        if locations:
            metros = [loc for loc in locations if loc["level"] == "metro"]
            return metros[0] if metros else locations[0]
        chicago = catalog.location_by_id("chicago")
        assert chicago is not None
        return chicago

    def _fact_names(self) -> tuple[str, str, str]:
        database = self.settings.snowflake_database
        schema = self.settings.snowflake_schema
        taxonomy = "REFTBL_JOB_TAXONOMY_V3_2"
        positions = self.settings.positions_table
        postings = self.settings.postings_table
        if self.gateway is not None:
            return (
                self.gateway.qualified(positions),
                self.gateway.qualified(postings),
                self.gateway.qualified(taxonomy),
            )
        return (
            f"{database}.{schema}.{positions}",
            f"{database}.{schema}.{postings}",
            f"{database}.{schema}.{taxonomy}",
        )

    def _use_rollup(self, role: dict) -> bool:
        # The serving table is keyed by ROLE_K1500_V3. A numeric leaf id still scans the facts.
        return bool(self.settings.market_rates_table) and not str(role["id"]).isdigit()

    def _statements(self, role: dict, locations: list[dict], focus: dict, seniority: str) -> list[str]:
        positions, postings, taxonomy = self._fact_names()
        models = [LocationIn(**{key: loc.get(key) for key in LocationIn.model_fields}) for loc in locations]
        focus_model = LocationIn(**{key: focus.get(key) for key in LocationIn.model_fields})
        if self._use_rollup(role):
            table = self.gateway.qualified(self.settings.market_rates_table) if self.gateway else self.settings.market_rates_table
            self._snapshot_labels = [self.settings.market_rates_table]
            self._rollup = True
            return [
                market_sql.rollup_by_location(table, role["label"], models, seniority),
                market_sql.rollup_by_seniority(table, role["label"], focus_model),
                "",
                "",
            ]
        self._rollup = False
        self._snapshot_labels = [positions.split(".")[-1], postings.split(".")[-1]]
        role_sql = market_sql.role_predicate(str(role["id"]), role["label"], taxonomy)
        return [
            market_sql.positions_by_location(positions, role_sql, models, seniority),
            market_sql.positions_by_seniority(positions, role_sql, focus_model),
            market_sql.postings_by_location(postings, role_sql, models, seniority),
            market_sql.postings_by_seniority(postings, role_sql, focus_model),
        ]

    def _evidence(self, statements: list[str], role: dict, locations: list[dict]) -> dict[str, Any]:
        return {
            "definitions": catalog.DEFINITIONS,
            "sql": [statement for statement in statements if statement],
            "snapshots": getattr(self, "_snapshot_labels", None) or [self.settings.positions_table, self.settings.postings_table],
            "duration_ms": 0,
            "row_count": 0,
            "data_source": "mock" if self.settings.use_mock else "snowflake",
            "caveats": list(catalog.CAVEATS),
            "role": role["label"],
            "locations": [loc["name"] for loc in locations],
        }

    def _live_rates(self, role: dict, focus: dict, locations: list[dict], seniority: str, statements: list[str]) -> dict[str, Any]:
        if self.gateway is None:
            raise NotConfigured("Snowflake is not configured")
        started = time.perf_counter()
        position_rows = self.gateway.query(statements[0])["rows"]
        band_rows = self.gateway.query(statements[1])["rows"]
        if getattr(self, "_rollup", False):
            demand_rows = position_rows
            demand_bands = band_rows
        else:
            demand_rows = self.gateway.query(statements[2])["rows"]
            demand_bands = self.gateway.query(statements[3])["rows"]
        elapsed = int((time.perf_counter() - started) * 1000)
        demand_by_id = {str(row.get("LOCATION_KEY")): row.get("DEMAND") or 0 for row in demand_rows}
        focus_row = next((row for row in position_rows if str(row.get("LOCATION_KEY")) == focus["id"]), None)
        metrics = {
            "hourly_rate": _round(focus_row.get("HOURLY_MEDIAN") or 0) if focus_row else None,
            "pay_low": _round(focus_row.get("HOURLY_P25") or 0) if focus_row else None,
            "pay_high": _round(focus_row.get("HOURLY_P75") or 0) if focus_row else None,
            "supply": int(focus_row.get("SUPPLY") or 0) if focus_row else 0,
            "demand": int(demand_by_id.get(focus["id"]) or 0),
        }
        bands = []
        demand_band = {str(row.get("SENIORITY_BAND")): int(row.get("DEMAND") or 0) for row in demand_bands}
        for row in band_rows:
            level = str(row.get("SENIORITY_BAND"))
            bands.append({
                "level": level,
                "median": _round(row.get("HOURLY_MEDIAN") or 0),
                "low": _round(row.get("HOURLY_P25") or 0),
                "high": _round(row.get("HOURLY_P75") or 0),
                "supply": int(row.get("SUPPLY") or 0),
                "demand": demand_band.get(level, 0),
            })
        evidence = self._evidence(statements, role, locations)
        evidence["duration_ms"] = elapsed
        evidence["row_count"] = len(position_rows) + len(band_rows)
        evidence["data_source"] = "snowflake"
        coverage = round(metrics["supply"] / metrics["demand"], 2) if metrics["demand"] else None
        chart = [band for band in bands if band["level"] != "Director"] or bands
        return {
            "role": {"id": role["id"], "label": role["label"], "family": role.get("family", role["label"])},
            "focus": {**focus, **metrics, "seniority": seniority, "coverage": coverage},
            "bands": chart,
            "talent": bands,
            "evidence": evidence,
        }

    def _live_compare(self, role: dict, locations: list[dict], seniority: str, statements: list[str]) -> dict[str, Any]:
        if self.gateway is None:
            raise NotConfigured("Snowflake is not configured")
        started = time.perf_counter()
        position_rows = self.gateway.query(statements[0])["rows"]
        demand_rows = position_rows if getattr(self, "_rollup", False) else self.gateway.query(statements[2])["rows"]
        elapsed = int((time.perf_counter() - started) * 1000)
        by_location = {str(row.get("LOCATION_KEY")): row for row in position_rows}
        demand = {str(row.get("LOCATION_KEY")): int(row.get("DEMAND") or 0) for row in demand_rows}
        columns = []
        for loc in locations:
            row = by_location.get(loc["id"])
            subtitle = "National benchmark" if loc["level"] == "country" else f"Metro · {loc['country']}"
            if loc["level"] == "state":
                subtitle = f"State · {loc['country']}"
            columns.append({
                "id": loc["id"],
                "name": loc["name"],
                "subtitle": subtitle,
                "level": loc["level"],
                "hourly_rate": _round(row.get("HOURLY_MEDIAN")) if row and row.get("HOURLY_MEDIAN") is not None else None,
                "pay_low": _round(row.get("HOURLY_P25")) if row and row.get("HOURLY_P25") is not None else None,
                "pay_high": _round(row.get("HOURLY_P75")) if row and row.get("HOURLY_P75") is not None else None,
                "supply": int(row.get("SUPPLY") or 0) if row else 0,
                "demand": demand.get(loc["id"], 0),
            })
        evidence = self._evidence([statements[0], statements[2]], role, locations)
        evidence["duration_ms"] = elapsed
        evidence["row_count"] = len(position_rows) + len(demand_rows)
        evidence["data_source"] = "snowflake"
        return {
            "role": {"id": role["id"], "label": role["label"], "family": role.get("family", role["label"])},
            "seniority": seniority,
            "columns": columns,
            "evidence": evidence,
        }

    def _live_board(self, role: dict, rank: str) -> dict[str, Any]:
        if self.gateway is None:
            raise NotConfigured("Snowflake is not configured")
        places = []
        seen: set[str] = set()
        for item in [*catalog.TOP_LOCATIONS, *catalog.MAP_POINTS]:
            if item["id"] in seen:
                continue
            known = catalog.location_by_id(item["id"])
            if known:
                seen.add(item["id"])
                places.append(known)
        anchor = places[0]
        statements = self._statements(role, places, anchor, "all")
        started = time.perf_counter()
        position_rows = self.gateway.query(statements[0])["rows"]
        demand_rows = position_rows if getattr(self, "_rollup", False) else self.gateway.query(statements[2])["rows"]
        elapsed = int((time.perf_counter() - started) * 1000)
        demand = {str(row.get("LOCATION_KEY")): int(row.get("DEMAND") or 0) for row in demand_rows}
        by_id = {place["id"]: place for place in places}
        rows = []
        for row in position_rows:
            key = str(row.get("LOCATION_KEY"))
            place = by_id.get(key)
            if place is None or row.get("HOURLY_MEDIAN") is None:
                continue
            supply = int(row.get("SUPPLY") or 0)
            openings = demand.get(key, 0)
            rows.append({
                "id": key,
                "name": place["name"],
                "region": place["subtitle"],
                "rate": _round(row.get("HOURLY_MEDIAN")),
                "ratio": f"{round(supply / 1000):02d} / {round(openings / 1000):02d}",
                "supply": supply,
                "demand": openings,
            })
        if rank == "greatest_supply":
            rows.sort(key=lambda item: -item["supply"])
        elif rank == "lowest_rate":
            rows.sort(key=lambda item: item["rate"])
        rate_by_id = {item["id"]: item for item in rows}
        points = []
        for point in catalog.MAP_POINTS:
            live = rate_by_id.get(point["id"])
            if live is None:
                continue
            points.append({
                **point,
                "rate": int(round(live["rate"])),
                "role": role["label"],
                "seniority": "All",
                "lowest": False,
            })
        if points and rank != "greatest_supply":
            cheapest = min(points, key=lambda point: point["rate"])["id"]
            points = [{**point, "lowest": point["id"] == cheapest} for point in points]
        evidence = self._evidence([statements[0], statements[2]], role, places)
        evidence["duration_ms"] = elapsed
        evidence["row_count"] = len(position_rows)
        evidence["data_source"] = "snowflake"
        return {
            "role": {"id": role["id"], "label": role["label"], "family": role.get("family", role["label"])},
            "top_locations": rows[:5],
            "map_points": points,
            "evidence": evidence,
        }
