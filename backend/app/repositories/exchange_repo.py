from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone

from app.repositories.base import BaseRepository
from app.models.exchange import Exchange


class ExchangeRepository(BaseRepository[Exchange]):

    def __init__(self, session: AsyncSession):
        super().__init__(Exchange, session)

    async def get_active(self) -> List[Exchange]:
        result = await self.session.execute(
            select(Exchange).where(Exchange.is_active == True)
        )
        return list(result.scalars().all())

    async def get_by_name(self, name: str) -> Optional[Exchange]:
        result = await self.session.execute(
            select(Exchange).where(Exchange.name == name)
        )
        return result.scalar_one_or_none()

    async def mark_success(self, exchange_id: int) -> None:
        await self.session.execute(
            update(Exchange)
            .where(Exchange.id == exchange_id)
            .values(last_success_at=datetime.now(timezone.utc), last_error=None)
        )

    async def mark_error(self, exchange_id: int, error: str) -> None:
        await self.session.execute(
            update(Exchange)
            .where(Exchange.id == exchange_id)
            .values(last_error=str(error)[:500])
        )

    async def get_health_summary(self) -> List[dict]:
        exchanges = await self.get_all(limit=50)
        return [
            {
                "id": e.id,
                "name": e.name,
                "is_active": e.is_active,
                "last_success_at": e.last_success_at.isoformat() if e.last_success_at else None,
                "last_error": e.last_error,
                "status": "healthy" if e.is_active and not e.last_error else
                          "degraded" if e.is_active and e.last_error else "offline",
            }
            for e in exchanges
        ]
