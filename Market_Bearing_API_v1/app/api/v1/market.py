from fastapi import APIRouter, Depends, Query

from app.schemas.market import MatchRequest, RatesRequest
from app.services.market import MarketService

router = APIRouter(prefix="/market", tags=["market"])


def _service() -> MarketService:
    from app.core.config import get_settings
    from app.repositories.snowflake import get_live_snowflake

    settings = get_settings()
    gateway = None if settings.use_mock else get_live_snowflake(settings)
    return MarketService(settings, gateway)


@router.get("/roles")
def roles(q: str = Query(default=""), service: MarketService = Depends(_service)) -> dict:
    return service.roles(q)


@router.get("/skills")
def skills(q: str = Query(default=""), service: MarketService = Depends(_service)) -> dict:
    return service.skills(q)


@router.get("/locations")
def locations(q: str = Query(default=""), service: MarketService = Depends(_service)) -> dict:
    return service.locations(q)


@router.post("/roles/match")
def match_roles(body: MatchRequest, service: MarketService = Depends(_service)) -> dict:
    return service.match_roles(body.skills)


@router.get("/board")
def board(
    role_id: str = Query(min_length=1),
    rank: str = Query(default="lowest_rate"),
    service: MarketService = Depends(_service),
) -> dict:
    if rank not in {"all", "lowest_rate", "greatest_supply"}:
        rank = "lowest_rate"
    return service.board(role_id, rank)


@router.post("/rates")
def rates(body: RatesRequest, service: MarketService = Depends(_service)) -> dict:
    return service.rates(body)


@router.post("/compare")
def compare(body: RatesRequest, service: MarketService = Depends(_service)) -> dict:
    return service.compare(body)
