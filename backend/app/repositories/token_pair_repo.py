from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.token_pair import TokenPair
from app.repositories.base import BaseRepository

class TokenPairRepository(BaseRepository[TokenPair]):
    def __init__(self):
        super().__init__(TokenPair)

    async def get_by_tokens(self, db: AsyncSession, base: str, quote: str) -> Optional[TokenPair]:
        result = await db.execute(
            select(TokenPair).filter(
                TokenPair.base_token == base,
                TokenPair.quote_token == quote
            )
        )
        return result.scalar_one_or_none()

token_pair_repo = TokenPairRepository()
