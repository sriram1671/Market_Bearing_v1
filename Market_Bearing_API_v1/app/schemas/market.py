from typing import Any, Literal

from pydantic import BaseModel, Field


class LocationIn(BaseModel):
    id: str = Field(max_length=80)
    name: str = Field(max_length=80)
    level: Literal["country", "state", "metro"]
    country: str = Field(max_length=80)
    state: str | None = Field(default=None, max_length=80)
    metro: str | None = Field(default=None, max_length=120)
    iso: str | None = Field(default=None, max_length=2)
    city_token: str | None = Field(default=None, max_length=80)


class MatchRequest(BaseModel):
    skills: list[str] = Field(default_factory=list, max_length=12)


class RatesRequest(BaseModel):
    role_id: str = Field(min_length=1, max_length=80)
    locations: list[LocationIn] = Field(default_factory=list, max_length=12)
    focus_location_id: str | None = None
    seniority: str = "all"
    rank: Literal["all", "lowest_rate", "greatest_supply"] = "all"


class Evidence(BaseModel):
    definitions: dict[str, str]
    sql: list[str]
    snapshots: list[str]
    duration_ms: int = 0
    row_count: int = 0
    data_source: str
    caveats: list[str]
