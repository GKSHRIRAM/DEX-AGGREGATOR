from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import structlog

from app.database import get_async_session
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.repositories.rate_repo import RateRepository
from app.repositories.token_pair_repo import TokenPairRepository
from app.repositories.exchange_repo import ExchangeRepository
from app.repositories.search_history_repo import SearchHistoryRepository
from app.models.search_history import SearchHistory
from app.engine.graph_builder import build_graph
from app.engine.route_calculator import calculate_routes, RouteResult

router = APIRouter(prefix="/swap", tags=["Swap"])
logger = structlog.get_logger(__name__)


class SwapQueryRequest(BaseModel):
    base_token: str
    quote_token: str
    amount: float
    max_hops: int = 3


class SwapQueryResponse(BaseModel):
    base_token: str
    quote_token: str
    amount: float
    routes: List[dict]
    best_route: Optional[dict]
    total_sources: int
    queried_at: str


@router.post("/query", response_model=SwapQueryResponse)
async def query_swap(
    req: SwapQueryRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    """
    Find optimal swap routes for the given token pair and amount.
    Runs Dijkstra + Bellman-Ford + per-exchange direct routes.
    Saves the result to search history.
    """
    from datetime import datetime, timezone

    base = req.base_token.upper()
    quote = req.quote_token.upper()

    pair_repo = TokenPairRepository(session)
    rate_repo = RateRepository(session)
    exchange_repo = ExchangeRepository(session)
    history_repo = SearchHistoryRepository(session)

    pair = await pair_repo.get_by_symbols(base, quote)
    if not pair:
        raise HTTPException(status_code=404, detail=f"No rate data found for {base}/{quote}")

    snapshots = await rate_repo.get_latest_for_pair(pair.id)
    if not snapshots:
        raise HTTPException(status_code=404, detail="No fresh rate data available")

    # Load related data for graph building
    exchanges = await exchange_repo.get_all(limit=20)
    exchange_name_map = {e.id: e.name for e in exchanges}

    # Ensure token_pair relationship is populated
    for snap in snapshots:
        snap.token_pair = pair

    graph = build_graph(snapshots, exchange_name_map)
    routes = calculate_routes(graph, base, quote, req.amount, req.max_hops)

    if not routes:
        raise HTTPException(status_code=404, detail="No viable routes found")

    routes_dict = [r.to_dict() for r in routes]
    best = routes_dict[0] if routes_dict else None

    # Save to search history
    hist = SearchHistory(
        user_id=current_user.id,
        pair_id=pair.id,
        amount=req.amount,
        best_route_json=best,
        queried_at=datetime.now(timezone.utc),
    )
    await history_repo.create(hist)
    await history_repo.trim_user_history(current_user.id, keep=50)

    queried_at = datetime.now(timezone.utc).isoformat()
    logger.info("swap_query", user_id=current_user.id, pair=f"{base}/{quote}",
                amount=req.amount, routes_found=len(routes))

    return SwapQueryResponse(
        base_token=base,
        quote_token=quote,
        amount=req.amount,
        routes=routes_dict,
        best_route=best,
        total_sources=len(set(s.exchange_id for s in snapshots)),
        queried_at=queried_at,
    )
