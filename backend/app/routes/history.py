from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.repositories.search_history_repo import SearchHistoryRepository
from app.repositories.token_pair_repo import TokenPairRepository

router = APIRouter(prefix="/history", tags=["Search History"])


@router.get("")
async def get_history(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Return the last 50 search queries for the authenticated user."""
    repo = SearchHistoryRepository(session)
    pair_repo = TokenPairRepository(session)
    records = await repo.get_user_history(current_user.id, limit=50)

    result = []
    for h in records:
        pair = await pair_repo.get_by_id(h.pair_id)
        result.append({
            "id": h.id,
            "pair": pair.symbol if pair else f"pair_{h.pair_id}",
            "amount": float(h.amount),
            "best_route": h.best_route_json,
            "queried_at": h.queried_at.isoformat(),
        })
    return {"count": len(result), "history": result}


@router.post("/rerun/{history_id}")
async def rerun_search(
    history_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Re-run a previous search by returning its stored params for the frontend to resubmit."""
    repo = SearchHistoryRepository(session)
    pair_repo = TokenPairRepository(session)

    hist = await repo.get_by_id_for_user(history_id, current_user.id)
    if not hist:
        raise HTTPException(status_code=404, detail="History record not found")

    pair = await pair_repo.get_by_id(hist.pair_id)
    return {
        "base_token": pair.base_token if pair else "",
        "quote_token": pair.quote_token if pair else "",
        "amount": float(hist.amount),
        "original_best_route": hist.best_route_json,
        "original_queried_at": hist.queried_at.isoformat(),
    }


@router.delete("/{history_id}")
async def delete_history(
    history_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """Delete a specific history entry for the authenticated user."""
    repo = SearchHistoryRepository(session)
    hist = await repo.get_by_id_for_user(history_id, current_user.id)
    if not hist:
        raise HTTPException(status_code=404, detail="History record not found")
    await repo.delete_by_id(history_id)
    return {"deleted": True}
