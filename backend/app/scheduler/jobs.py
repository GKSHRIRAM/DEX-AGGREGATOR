import structlog
from app.database import AsyncSessionLocal
from app.services.ingestion_service import run_ingestion
from app.services.staleness_service import flag_stale_records, archive_old_records

logger = structlog.get_logger(__name__)


async def ingestion_job():
    """30-second scheduled job: scrape all sources and persist new rate snapshots."""
    logger.info("ingestion_job_start")
    try:
        async with AsyncSessionLocal() as session:
            summary = await run_ingestion(session)
            await session.commit()
        logger.info("ingestion_job_done", summary=summary)
    except Exception as e:
        logger.error("ingestion_job_failed", error=str(e))


async def staleness_job():
    """Run after ingestion: flag records older than 60s as stale."""
    try:
        async with AsyncSessionLocal() as session:
            count = await flag_stale_records(session)
            await session.commit()
        if count:
            logger.info("staleness_job_done", flagged=count)
    except Exception as e:
        logger.error("staleness_job_failed", error=str(e))


async def archival_job():
    """Daily job: hard-delete records older than 30 days."""
    logger.info("archival_job_start")
    try:
        async with AsyncSessionLocal() as session:
            count = await archive_old_records(session, days=30)
            await session.commit()
        logger.info("archival_job_done", deleted=count)
    except Exception as e:
        logger.error("archival_job_failed", error=str(e))
