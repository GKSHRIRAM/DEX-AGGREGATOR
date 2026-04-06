from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models import Exchange
from app.repositories.base import BaseRepository

class ExchangeRepository(BaseRepository[Exchange]):
    def __init__(self):
        super().__init__(Exchange)

    async def get_active_exchanges(self, db: AsyncSession) -> List[Exchange]:
        result = await db.execute(select(Exchange).filter(Exchange.is_active_str == "active"))
        return list(result.scalars().all())

exchange_repo = ExchangeRepository()
