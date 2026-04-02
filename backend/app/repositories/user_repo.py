from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.repositories.base import BaseRepository
from app.models.user import User, UserRole


class UserRepository(BaseRepository[User]):

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()

    async def email_exists(self, email: str) -> bool:
        return await self.get_by_email(email) is not None

    async def get_all_users(self, limit: int = 100) -> List[User]:
        result = await self.session.execute(
            select(User).limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_role(self, role: UserRole) -> int:
        from sqlalchemy import func
        result = await self.session.execute(
            select(func.count(User.id)).where(User.role == role)
        )
        return result.scalar_one()
