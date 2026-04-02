from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.repositories.base import BaseRepository
from app.models.token_pair import TokenPair


class TokenPairRepository(BaseRepository[TokenPair]):

    def __init__(self, session: AsyncSession):
        super().__init__(TokenPair, session)

    async def get_by_symbols(self, base: str, quote: str) -> Optional[TokenPair]:
        result = await self.session.execute(
            select(TokenPair).where(
                TokenPair.base_token == base.upper(),
                TokenPair.quote_token == quote.upper(),
            )
        )
        return result.scalar_one_or_none()

    async def get_or_create(self, base: str, quote: str) -> TokenPair:
        pair = await self.get_by_symbols(base, quote)
        if not pair:
            pair = TokenPair(base_token=base.upper(), quote_token=quote.upper())
            self.session.add(pair)
            await self.session.flush()
            await self.session.refresh(pair)
        return pair

    async def get_all_symbols(self) -> List[str]:
        result = await self.session.execute(select(TokenPair))
        pairs = result.scalars().all()
        return [p.symbol for p in pairs]
