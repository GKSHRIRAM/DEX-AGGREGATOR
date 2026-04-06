import asyncio
import structlog
from datetime import datetime, timezone
from app.database import AsyncSessionLocal
from app.models import Exchange, TokenPair, RateSnapshot, API_Request_Log, API_Error_Log
from app.repositories.rate_snapshot_repo import rate_snapshot_repo
from sqlalchemy.future import select

from app.scrapers.dex_scrapers import (
    OneInchScraper, OdosScraper, CurveScraper, 
    UniswapV3Scraper, CowSwapScraper
)

logger = structlog.get_logger(__name__)

async def fetch_dex_rates_job():
    logger.info("Starting DEX rate fetch job...")
    
    async with AsyncSessionLocal() as session:
        # Load active exchanges and pairs
        exchanges_res = await session.execute(select(Exchange).filter(Exchange.is_active_str == "active"))
        exchanges = exchanges_res.scalars().all()
        
        pairs_res = await session.execute(select(TokenPair))
        pairs = [{"id": p.id, "base_token": p.base_token, "quote_token": p.quote_token} for p in pairs_res.scalars().all()]
        
        if not exchanges or not pairs:
            logger.warning("No active exchanges or pairs found.")
            return

        # Initialize scrapers
        scrapers = []
        for ex in exchanges:
            if ex.name == "1inch": scrapers.append(OneInchScraper(ex.id))
            elif ex.name == "Odos": scrapers.append(OdosScraper(ex.id))
            elif ex.name == "Curve": scrapers.append(CurveScraper(ex.id))
            elif ex.name == "Uniswap V3": scrapers.append(UniswapV3Scraper(ex.id))
            elif ex.name == "CoW Swap": scrapers.append(CowSwapScraper(ex.id))

        if not scrapers:
            return
            
        # Concurrently fetch from all
        fetch_tasks = [scraper.fetch_rates(pairs) for scraper in scrapers]
        results = await asyncio.gather(*fetch_tasks, return_exceptions=True)
        
        snapshots_to_insert = []
        for scraper, scraper_res in zip(scrapers, results):
            req_log = API_Request_Log(
                provider_id=scraper.exchange_id,
                endpoint=f"https://{scraper.exchange_name.lower().replace(' ', '')}.api/rates",
                status="SUCCESS",
                response_time_ms=85.5 # Mock telemetry
            )
            session.add(req_log)
            await session.flush() # Generate request_id
            
            if isinstance(scraper_res, Exception):
                logger.error(f"Scraper failed: {scraper.exchange_name}", error=str(scraper_res))
                req_log.status = "FAILED"
                session.add(API_Error_Log(
                    provider_id=scraper.exchange_id,
                    request_id=req_log.request_id,
                    error_message=str(scraper_res),
                    error_code="SCRAPER_ERR"
                ))
                continue
                
            for rate_data in scraper_res:
                snapshots_to_insert.append(
                    RateSnapshot(
                        exchange_id=scraper.exchange_id,
                        pair_id=rate_data["pair_id"],
                        rate=rate_data["rate"],
                        gas_fee=rate_data["gas_fee"],
                        commission=rate_data["commission"],
                        slippage=rate_data["slippage"],
                        is_stale=False
                    )
                )

        if snapshots_to_insert:
            session.add_all(snapshots_to_insert)
            
            # Archive stale rates (> 60s)
            stale_count = await rate_snapshot_repo.mark_stale_rates(session, seconds_threshold=60)
            
            await session.commit()
            logger.info("DEX rate fetch completed.", new_rates=len(snapshots_to_insert), stale_marked=stale_count)
