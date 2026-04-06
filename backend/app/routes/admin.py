from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_session

router = APIRouter()

@router.get("/metrics")
async def get_admin_metrics(db: AsyncSession = Depends(get_async_session)):
    from sqlalchemy import func
    from sqlalchemy.future import select
    from app.models.user import User
    from app.models.rate_snapshot import RateSnapshot
    
    # Simple metrics
    users_count = await db.scalar(select(func.count()).select_from(User))
    active_rates = await db.scalar(select(func.count()).select_from(RateSnapshot).filter(RateSnapshot.is_stale == False))
    stale_rates = await db.scalar(select(func.count()).select_from(RateSnapshot).filter(RateSnapshot.is_stale == True))
    
    return {
        "metrics": {
            "total_users": users_count,
            "active_liquidity_nodes": active_rates,
            "archived_rates": stale_rates,
            "uptime": "99.99%",
            "db_latency_ms": 12 # simulated
        }
    }
