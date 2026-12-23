from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health(settings: Settings = Depends(get_settings)) -> dict:
    return {
        "status": "ok",
        "service": "Market Bearings API",
        "snowflake_mode": "mock" if settings.use_mock else "live",
        "snowflake_configured": settings.snowflake_configured,
        "llm_configured": settings.llm_configured,
        "positions_table": settings.positions_table,
        "postings_table": settings.postings_table,
    }
