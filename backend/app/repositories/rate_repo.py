from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timedelta, timezone

from app.repositories.base import BaseRepository
from app.models.rate_snapshot import RateSnapshot
from app.models.exchange import Exchange
from app.models.token_pair import TokenPair


class RateRepository(BaseRepository[RateSnapshot]):

    def __init__(self, session: AsyncSession):
        super().__init__(RateSnapshot, session)

    async def get_latest_for_pair(self, pair_id: int) -> List[RateSnapshot]:
        """Get freshest non-stale rate per exchange for a given pair."""
        result = await self.session.execute(
            select(RateSnapshot)
            .where(
                RateSnapshot.pair_id == pair_id,
                RateSnapshot.is_stale == False,
            )
            .order_by(RateSnapshot.captured_at.desc())
            .limit(50)
        )
        return list(result.scalars().all())

    async def get_all_latest(self) -> List[RateSnapshot]:
        """Get the single most recent record per (exchange, pair) combination."""
        from sqlalchemy import func
        subq = (
            select(
                RateSnapshot.exchange_id,
                RateSnapshot.pair_id,
                func.max(RateSnapshot.captured_at).label("max_time"),
            )
            .where(RateSnapshot.is_stale == False)
            .group_by(RateSnapshot.exchange_id, RateSnapshot.pair_id)
            .subquery()
        )
        result = await self.session.execute(
            select(RateSnapshot).join(
                subq,
                (RateSnapshot.exchange_id == subq.c.exchange_id) &
                (RateSnapshot.pair_id == subq.c.pair_id) &
                (RateSnapshot.captured_at == subq.c.max_time),
            )
        )
        return list(result.scalars().all())

    async def flag_stale(self, threshold_seconds: int = 60) -> int:
        """Mark records older than threshold as stale. Returns count updated."""
        cutoff = datetime.now(timezone.utc) - timedelta(seconds=threshold_seconds)
        result = await self.session.execute(
            update(RateSnapshot)
            .where(
                RateSnapshot.captured_at < cutoff,
                RateSnapshot.is_stale == False,
            )
            .values(is_stale=True)
        )
        return result.rowcount

    async def delete_older_than_days(self, days: int = 30) -> int:
        """Hard-delete records older than N days (archival)."""
        from sqlalchemy import delete
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        result = await self.session.execute(
            delete(RateSnapshot).where(RateSnapshot.captured_at < cutoff)
        )
        return result.rowcount

    async def get_history_for_pair(
        self, pair_id: int, hours: int = 24, limit: int = 500
    ) -> List[RateSnapshot]:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        result = await self.session.execute(
            select(RateSnapshot)
            .where(
                RateSnapshot.pair_id == pair_id,
                RateSnapshot.captured_at >= cutoff,
            )
            .order_by(RateSnapshot.captured_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
