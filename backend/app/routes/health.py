from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.database import get_async_session
from app.repositories.exchange_repo import ExchangeRepository
from app.repositories.rate_repo import RateRepository

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health_check():
    """Basic liveness probe."""
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@router.get("/metrics")
async def metrics(session: AsyncSession = Depends(get_async_session)):
    """Basic metrics — source count, rate record count, uptime."""
    exchange_repo = ExchangeRepository(session)
    rate_repo = RateRepository(session)

    active_sources = await exchange_repo.get_active()
    total_rates = await rate_repo.count()

    return {
        "active_sources": len(active_sources),
        "total_rate_records": total_rates,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
