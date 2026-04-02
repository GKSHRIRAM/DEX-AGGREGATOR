from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.repositories.base import BaseRepository
from app.models.watchlist import Watchlist


class WatchlistRepository(BaseRepository[Watchlist]):

    def __init__(self, session: AsyncSession):
        super().__init__(Watchlist, session)

    async def get_user_watchlist(self, user_id: int) -> List[Watchlist]:
        result = await self.session.execute(
            select(Watchlist)
            .where(Watchlist.user_id == user_id)
            .order_by(Watchlist.created_at.desc())
        )
        return list(result.scalars().all())

    async def exists(self, user_id: int, pair_id: int) -> bool:
        result = await self.session.execute(
            select(Watchlist).where(
                Watchlist.user_id == user_id,
                Watchlist.pair_id == pair_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def get_for_user_and_pair(self, user_id: int, pair_id: int) -> Optional[Watchlist]:
        result = await self.session.execute(
            select(Watchlist).where(
                Watchlist.user_id == user_id,
                Watchlist.pair_id == pair_id,
            )
        )
        return result.scalar_one_or_none()
