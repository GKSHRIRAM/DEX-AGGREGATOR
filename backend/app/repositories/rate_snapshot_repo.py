from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from app.models.rate_snapshot import RateSnapshot
from app.repositories.base import BaseRepository
from datetime import datetime, timezone, timedelta

class RateSnapshotRepository(BaseRepository[RateSnapshot]):
    def __init__(self):
        super().__init__(RateSnapshot)

    async def get_latest_rates(self, db: AsyncSession) -> List[RateSnapshot]:
        # Return all non-stale rates
        result = await db.execute(
            select(RateSnapshot).filter(RateSnapshot.is_stale == False)
        )
        return list(result.scalars().all())
        
    async def mark_stale_rates(self, db: AsyncSession, seconds_threshold: int = 60) -> int:
        threshold_time = datetime.now(timezone.utc) - timedelta(seconds=seconds_threshold)
        result = await db.execute(
            update(RateSnapshot)
            .where(RateSnapshot.captured_at < threshold_time, RateSnapshot.is_stale == False)
            .values(is_stale=True)
        )
        await db.flush()
        return result.rowcount

    async def get_historical_rates(self, db: AsyncSession, base: str, quote: str, hours: int = 24) -> List[RateSnapshot]:
        from app.models.schema import Market_Pair
        threshold_time = datetime.now(timezone.utc) - timedelta(hours=hours)
        
        # Subquery to find pair_id
        pair_sub = select(Market_Pair.id).where(
            (Market_Pair.base_token == base) & (Market_Pair.quote_token == quote)
        ).scalar_subquery()
        
        result = await db.execute(
            select(RateSnapshot)
            .filter(RateSnapshot.pair_id == pair_sub, RateSnapshot.captured_at >= threshold_time)
            .order_by(RateSnapshot.captured_at.asc())
        )
        return list(result.scalars().all())

rate_snapshot_repo = RateSnapshotRepository()
