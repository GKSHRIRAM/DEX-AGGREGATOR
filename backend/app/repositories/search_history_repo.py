from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from app.models.search_history import SearchHistory
from app.repositories.base import BaseRepository

class SearchHistoryRepository(BaseRepository[SearchHistory]):
    def __init__(self):
        super().__init__(SearchHistory)

    async def get_user_history(self, db: AsyncSession, user_id: int, limit: int = 50) -> List[SearchHistory]:
        result = await db.execute(
            select(SearchHistory)
            .filter(SearchHistory.user_id == user_id)
            .order_by(desc(SearchHistory.queried_at))
            .limit(limit)
        )
        return list(result.scalars().all())

search_history_repo = SearchHistoryRepository()
