from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from typing import TypeVar, Generic, Type, Optional, List, Any
from sqlalchemy.inspection import inspect

T = TypeVar("T")

class BaseRepository(Generic[T]):
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class

    def _get_primary_key(self):
        return inspect(self.model_class).primary_key[0]

    async def get_by_id(self, db: AsyncSession, id: Any) -> Optional[T]:
        pk = self._get_primary_key()
        result = await db.execute(select(self.model_class).filter(pk == id))
        return result.scalar_one_or_none()

    async def get_all(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[T]:
        result = await db.execute(select(self.model_class).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def create(self, db: AsyncSession, *, obj_in: dict) -> T:
        db_obj = self.model_class(**obj_in)
        db.add(db_obj)
        await db.flush()
        return db_obj

    async def update(self, db: AsyncSession, *, db_obj: T, obj_in: dict) -> T:
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        await db.flush()
        return db_obj

    async def delete(self, db: AsyncSession, *, id: Any) -> bool:
        pk = self._get_primary_key()
        result = await db.execute(delete(self.model_class).where(pk == id))
        await db.flush()
        return result.rowcount > 0
