from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.database import get_async_session
from app.middleware.auth_middleware import get_current_admin
from app.models.user import User, UserRole
from app.repositories.exchange_repo import ExchangeRepository
from app.repositories.user_repo import UserRepository
from app.repositories.rate_repo import RateRepository

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/health")
async def system_health(
    session: AsyncSession = Depends(get_async_session),
    admin: User = Depends(get_current_admin),
):
    """System health overview — source status, record counts, data freshness."""
    exchange_repo = ExchangeRepository(session)
    rate_repo = RateRepository(session)
    user_repo = UserRepository(session)

    sources = await exchange_repo.get_health_summary()
    total_rates = await rate_repo.count()
    stale_count = 0  # Would need a dedicated count query — use approximate

    user_count = await user_repo.count()
    admin_count = await user_repo.count_by_role(UserRole.admin)

    healthy_sources = sum(1 for s in sources if s["status"] == "healthy")
    degraded_sources = sum(1 for s in sources if s["status"] == "degraded")
    offline_sources  = sum(1 for s in sources if s["status"] == "offline")

    return {
        "status": "healthy" if healthy_sources >= 4 else "degraded",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "total": len(sources),
            "healthy": healthy_sources,
            "degraded": degraded_sources,
            "offline": offline_sources,
        },
        "data": {
            "total_rate_records": total_rates,
        },
        "users": {
            "total": user_count,
            "admins": admin_count,
            "standard": user_count - admin_count,
        },
    }


@router.get("/sources")
async def source_status(
    session: AsyncSession = Depends(get_async_session),
    admin: User = Depends(get_current_admin),
):
    """Detailed per-source status for the admin dashboard."""
    exchange_repo = ExchangeRepository(session)
    return {"sources": await exchange_repo.get_health_summary()}


@router.get("/users")
async def list_users(
    session: AsyncSession = Depends(get_async_session),
    admin: User = Depends(get_current_admin),
):
    """List all users — admin only."""
    user_repo = UserRepository(session)
    users = await user_repo.get_all_users(limit=200)
    return {
        "count": len(users),
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "role": u.role.value,
                "created_at": u.created_at.isoformat(),
            }
            for u in users
        ],
    }
