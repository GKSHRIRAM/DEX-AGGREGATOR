from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.watchlist import Watchlist
from app.repositories.base import BaseRepository

class WatchlistRepository(BaseRepository[Watchlist]):
    def __init__(self):
        super().__init__(Watchlist)

    async def get_user_watchlist(self, db: AsyncSession, user_id: int) -> List[Watchlist]:
        result = await db.execute(
            select(Watchlist).filter(Watchlist.user_id == user_id)
        )
        return list(result.scalars().all())

watchlist_repo = WatchlistRepository()
