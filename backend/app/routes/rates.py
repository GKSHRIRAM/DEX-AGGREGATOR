from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_session
from app.repositories.rate_snapshot_repo import rate_snapshot_repo

router = APIRouter()

@router.get("/all")
async def get_all_rates(db: AsyncSession = Depends(get_async_session)):
    # Returns all non-stale rate snapshots
    from sqlalchemy.future import select
    from sqlalchemy.orm import selectinload
    from app.models.rate_snapshot import RateSnapshot
    
    result = await db.execute(
        select(RateSnapshot)
        .options(selectinload(RateSnapshot.pair), selectinload(RateSnapshot.exchange))
        .filter(RateSnapshot.is_stale == False)
    )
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
