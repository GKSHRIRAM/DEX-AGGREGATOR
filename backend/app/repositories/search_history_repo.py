from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.repositories.base import BaseRepository
from app.models.search_history import SearchHistory


class SearchHistoryRepository(BaseRepository[SearchHistory]):

    def __init__(self, session: AsyncSession):
        super().__init__(SearchHistory, session)

    async def get_user_history(self, user_id: int, limit: int = 50) -> List[SearchHistory]:
        result = await self.session.execute(
            select(SearchHistory)
            .where(SearchHistory.user_id == user_id)
            .order_by(SearchHistory.queried_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id_for_user(self, history_id: int, user_id: int) -> Optional[SearchHistory]:
        result = await self.session.execute(
            select(SearchHistory).where(
                SearchHistory.id == history_id,
                SearchHistory.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def trim_user_history(self, user_id: int, keep: int = 50) -> None:
        """Keep only the last `keep` records for a user."""
        result = await self.session.execute(
            select(SearchHistory.id)
            .where(SearchHistory.user_id == user_id)
            .order_by(SearchHistory.queried_at.desc())
            .offset(keep)
        )
        old_ids = [row[0] for row in result.fetchall()]
        if old_ids:
            await self.session.execute(
                delete(SearchHistory).where(SearchHistory.id.in_(old_ids))
            )
