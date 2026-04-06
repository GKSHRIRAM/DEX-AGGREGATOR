from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_session
from app.repositories.search_history_repo import search_history_repo
from app.repositories.watchlist_repo import watchlist_repo
from app.middleware.auth_middleware import get_current_user
from app.models import User

router = APIRouter()

@router.get("/history")
async def get_search_history(
    db: AsyncSession = Depends(get_async_session),
    active_user: User = Depends(get_current_user)
):
    history = await search_history_repo.get_user_history(db, user_id=active_user.id)
    return {"history": history}

@router.get("/watchlist")
async def get_watchlist(
    db: AsyncSession = Depends(get_async_session),
    active_user: User = Depends(get_current_user)
):
    items = await watchlist_repo.get_user_watchlist(db, user_id=active_user.id)
    return {"watchlist": items}
