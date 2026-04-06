from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_session
from app.repositories.rate_snapshot_repo import rate_snapshot_repo

router = APIRouter()

@router.get("/all")
async def get_all_rates(
    base: str = None, 
    quote: str = None,
    db: AsyncSession = Depends(get_async_session)
):
    # Returns all non-stale rate snapshots, optionally filtered by pair
    from sqlalchemy.future import select
    from sqlalchemy.orm import selectinload
    from app.models.schema import Exchange_Rate as RateSnapshot, Market_Pair
    
    query = select(RateSnapshot).options(
        selectinload(RateSnapshot.pair), 
        selectinload(RateSnapshot.exchange)
    ).filter(RateSnapshot.is_stale == False)

    if base and quote:
        pair_sub = select(Market_Pair.id).where(
            (Market_Pair.base_token == base) & (Market_Pair.quote_token == quote)
        ).scalar_subquery()
        query = query.filter(RateSnapshot.pair_id == pair_sub)
    
    result = await db.execute(query)
    snapshots = result.scalars().all()
    
    data = []
    for s in snapshots:
        data.append({
            "id": s.id,
            "exchange": s.exchange.name,
            "pair": f"{s.pair.base_token}/{s.pair.quote_token}",
            "rate": float(s.rate),
            "gas_fee": float(s.gas_fee),
            "commission": float(s.commission),
            "slippage": float(s.slippage),
            "captured_at": s.captured_at
        })
        
    return {"rates": data}

@router.get("/history")
async def get_rate_history(
    base: str, 
    quote: str, 
    hours: int = 24,
    db: AsyncSession = Depends(get_async_session)
):
    from sqlalchemy.orm import selectinload
    from app.models.schema import Exchange_Rate as RateSnapshot
    from collections import defaultdict
    
    snapshots = await rate_snapshot_repo.get_historical_rates(db, base, quote, hours)
    
    # Bundle by exchange for easier charting
    history = defaultdict(list)
    for s in snapshots:
        # We need to eager load exchange name if not already there
        # For now, let's assume we can just get the ID and map it or use join
        # To be safe, let's just return the flat list and let the frontend group it
        history[s.exchange_id].append({
            "rate": float(s.rate),
            "timestamp": s.captured_at
        })
    
    # Actually, the most robust way for the chart is a simple flat list of snapshots 
    # with exchange names included.
    from sqlalchemy.future import select
    from app.models.schema import API_Provider
    
    # Get exchange names mapping
    ex_res = await db.execute(select(API_Provider))
    ex_map = {e.id: e.name for e in ex_res.scalars().all()}

    flat_data = []
    for s in snapshots:
        flat_data.append({
            "exchange": ex_map.get(s.exchange_id, "Unknown"),
            "rate": float(s.rate),
            "timestamp": s.captured_at
        })

    return {"history": flat_data}
