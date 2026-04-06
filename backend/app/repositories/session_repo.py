from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.session import Session
from app.repositories.base import BaseRepository

class SessionRepository(BaseRepository[Session]):
    def __init__(self):
        super().__init__(Session)

    async def get_by_token(self, db: AsyncSession, token: str) -> Optional[Session]:
        result = await db.execute(select(Session).filter(Session.token == token))
        return result.scalar_one_or_none()

session_repo = SessionRepository()
