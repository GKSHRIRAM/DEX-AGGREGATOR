import structlog
from config import settings

logger = structlog.get_logger(__name__)


async def flag_stale_records(session) -> int:
    """Mark records older than STALE_THRESHOLD_SECONDS as stale."""
    from app.repositories.rate_repo import RateRepository
    repo = RateRepository(session)
    count = await repo.flag_stale(settings.STALE_THRESHOLD_SECONDS)
    if count:
        logger.info("stale_flagged", count=count,
                    threshold_seconds=settings.STALE_THRESHOLD_SECONDS)
    return count


async def archive_old_records(session, days: int = 30) -> int:
    """Delete records older than `days` days to enforce 30-day retention."""
    from app.repositories.rate_repo import RateRepository
    repo = RateRepository(session)
    count = await repo.delete_older_than_days(days)
    if count:
        logger.info("archive_complete", deleted_rows=count, retention_days=days)
    return count
