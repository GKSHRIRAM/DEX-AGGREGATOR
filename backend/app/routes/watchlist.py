from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.models.watchlist import Watchlist
from app.repositories.watchlist_repo import WatchlistRepository
from app.repositories.token_pair_repo import TokenPairRepository
from app.repositories.rate_repo import RateRepository
from app.repositories.exchange_repo import ExchangeRepository
from datetime import datetime, timezone

router = APIRouter(prefix="/watchlist", tags=["Watchlist"])


class AddWatchlistRequest(BaseModel):
    base_token: str
    quote_token: str


@router.get("")
async def get_watchlist(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Return all watched token pairs with latest rate and 24h change."""
    wl_repo = WatchlistRepository(session)
    pair_repo = TokenPairRepository(session)
    rate_repo = RateRepository(session)

    items = await wl_repo.get_user_watchlist(current_user.id)
    result = []

    for item in items:
        pair = await pair_repo.get_by_id(item.pair_id)
        if not pair:
            continue

        snapshots = await rate_repo.get_latest_for_pair(pair.id)
        latest_rate = None
        if snapshots:
            rates = [float(s.rate) for s in snapshots]
            latest_rate = max(rates)

        # Approximate 24h change from historical data
        hist = await rate_repo.get_history_for_pair(pair.id, hours=24, limit=100)
        change_24h = None
        if hist and len(hist) > 1:
            first = float(hist[-1].rate)
            last  = float(hist[0].rate)
            change_24h = round(((last - first) / first) * 100, 2) if first else None

        result.append({
            "id": item.id,
            "pair": pair.symbol,
            "base_token": pair.base_token,
            "quote_token": pair.quote_token,
            "latest_rate": latest_rate,
            "change_24h_pct": change_24h,
            "added_at": item.created_at.isoformat(),
        })

    return {"count": len(result), "watchlist": result}


@router.post("", status_code=201)
async def add_to_watchlist(
    req: AddWatchlistRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Add a token pair to the user's watchlist."""
    wl_repo = WatchlistRepository(session)
    pair_repo = TokenPairRepository(session)

    pair = await pair_repo.get_or_create(req.base_token.upper(), req.quote_token.upper())

    if await wl_repo.exists(current_user.id, pair.id):
        raise HTTPException(status_code=409, detail="Pair already in watchlist")

    entry = Watchlist(user_id=current_user.id, pair_id=pair.id)
    entry = await wl_repo.create(entry)
    return {"id": entry.id, "pair": pair.symbol, "added_at": entry.created_at.isoformat()}


@router.delete("/{watchlist_id}")
async def remove_from_watchlist(
    watchlist_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Remove a pair from the user's watchlist."""
    wl_repo = WatchlistRepository(session)
    item = await wl_repo.get_by_id(watchlist_id)

    if not item or item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Watchlist entry not found")

    await wl_repo.delete_by_id(watchlist_id)
    return {"deleted": True}
