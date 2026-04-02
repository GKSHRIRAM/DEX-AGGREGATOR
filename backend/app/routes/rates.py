from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, timezone

from app.database import get_async_session
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.repositories.rate_repo import RateRepository
from app.repositories.token_pair_repo import TokenPairRepository
from app.repositories.exchange_repo import ExchangeRepository

router = APIRouter(prefix="/rates", tags=["Rates"])


def _format_snapshot(snap, exchange_name: str, pair_symbol: str) -> dict:
    age_seconds = (datetime.now(timezone.utc) - snap.captured_at.replace(tzinfo=timezone.utc)).total_seconds()
    freshness = "fresh" if age_seconds < 30 else "aging" if age_seconds < 60 else "stale"
    return {
        "id": snap.id,
        "exchange": exchange_name,
        "pair": pair_symbol,
        "rate": float(snap.rate),
        "gas_fee_usd": float(snap.gas_fee),
        "commission_pct": float(snap.commission) * 100,
        "slippage_pct": float(snap.slippage) * 100,
        "effective_rate": snap.effective_rate,
        "is_stale": snap.is_stale,
        "captured_at": snap.captured_at.isoformat(),
        "age_seconds": round(age_seconds, 1),
        "freshness": freshness,
    }


@router.get("/{base}/{quote}")
async def get_rates_for_pair(
    base: str,
    quote: str,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """All exchange rates for a specific token pair with freshness indicator."""
    pair_repo = TokenPairRepository(session)
    rate_repo = RateRepository(session)
    exchange_repo = ExchangeRepository(session)

    pair = await pair_repo.get_by_symbols(base.upper(), quote.upper())
    if not pair:
        raise HTTPException(status_code=404, detail=f"Pair {base.upper()}/{quote.upper()} not found")

    snapshots = await rate_repo.get_latest_for_pair(pair.id)
    exchanges = {e.id: e.name for e in await exchange_repo.get_all(limit=20)}

    formatted = [
        _format_snapshot(s, exchanges.get(s.exchange_id, "Unknown"), pair.symbol)
        for s in snapshots
    ]
    formatted.sort(key=lambda x: x["effective_rate"], reverse=True)

    return {
        "pair": pair.symbol,
        "count": len(formatted),
        "rates": formatted,
    }


@router.get("/latest/all")
async def get_all_latest_rates(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Most recent rate per (exchange, pair) combination across all pairs."""
    rate_repo = RateRepository(session)
    exchange_repo = ExchangeRepository(session)
    pair_repo = TokenPairRepository(session)

    snapshots = await rate_repo.get_all_latest()
    exchanges = {e.id: e.name for e in await exchange_repo.get_all(limit=20)}

    # Build pair lookup
    pair_ids = list({s.pair_id for s in snapshots})
    pairs = {}
    for pid in pair_ids:
        p = await pair_repo.get_by_id(pid)
        if p:
            pairs[pid] = p

    formatted = [
        _format_snapshot(
            s,
            exchanges.get(s.exchange_id, "Unknown"),
            pairs[s.pair_id].symbol if s.pair_id in pairs else f"pair_{s.pair_id}",
        )
        for s in snapshots if s.pair_id in pairs
    ]

    return {"count": len(formatted), "rates": formatted}


@router.get("/history/{base}/{quote}")
async def get_rate_history(
    base: str,
    quote: str,
    hours: int = Query(default=24, le=168),
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Historical rate data for charting (last N hours)."""
    pair_repo = TokenPairRepository(session)
    rate_repo = RateRepository(session)
    exchange_repo = ExchangeRepository(session)

    pair = await pair_repo.get_by_symbols(base.upper(), quote.upper())
    if not pair:
        raise HTTPException(status_code=404, detail="Pair not found")

    snapshots = await rate_repo.get_history_for_pair(pair.id, hours=hours)
    exchanges = {e.id: e.name for e in await exchange_repo.get_all(limit=20)}

    records = [
        {
            "exchange": exchanges.get(s.exchange_id, "Unknown"),
            "rate": float(s.rate),
            "captured_at": s.captured_at.isoformat(),
        }
        for s in snapshots
    ]

    return {"pair": pair.symbol, "hours": hours, "count": len(records), "data": records}
