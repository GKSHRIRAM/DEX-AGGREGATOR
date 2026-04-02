import asyncio
import structlog
from typing import List, Dict
from datetime import datetime, timezone

from app.scrapers.base_scraper import RateRecord
from app.scrapers.oneinch import OneInchScraper
from app.scrapers.coingecko import CoinGeckoScraper
from app.scrapers.dexscreener import DexScreenerScraper
from app.scrapers.odos import OdosScraper
from app.scrapers.cowswap import CowSwapScraper
from app.scrapers.cryptoarbitrage import CryptoArbitrageScraper

from app.models.rate_snapshot import RateSnapshot
from app.models.exchange import Exchange
from app.models.token_pair import TokenPair

logger = structlog.get_logger(__name__)

# Registry of all scrapers
SCRAPERS = [
    OneInchScraper(),
    CoinGeckoScraper(),
    DexScreenerScraper(),
    OdosScraper(),
    CowSwapScraper(),
    CryptoArbitrageScraper(),
]


async def run_ingestion(session) -> Dict[str, int]:
    """
    Orchestrate all scrapers concurrently.
    Persist results to DB. Returns per-source record counts.
    """
    from app.repositories.exchange_repo import ExchangeRepository
    from app.repositories.rate_repo import RateRepository
    from app.repositories.token_pair_repo import TokenPairRepository

    exchange_repo = ExchangeRepository(session)
    rate_repo = RateRepository(session)
    pair_repo = TokenPairRepository(session)

    # Seed exchanges if not present
    await _seed_exchanges(exchange_repo)
    exchange_map = {e.name: e for e in await exchange_repo.get_all(limit=20)}

    # Run all scrapers concurrently
    results = await asyncio.gather(
        *[scraper.safe_fetch() for scraper in SCRAPERS],
        return_exceptions=True,
    )

    summary: Dict[str, int] = {}
    snapshots: List[RateSnapshot] = []

    for scraper, result in zip(SCRAPERS, results):
        if isinstance(result, Exception):
            logger.error("scraper_exception", scraper=scraper.name, error=str(result))
            await exchange_repo.mark_error(
                exchange_map[scraper.name].id if scraper.name in exchange_map else -1,
                str(result)
            )
            summary[scraper.name] = 0
            continue

        records: List[RateRecord] = result
        exchange = exchange_map.get(scraper.name)
        if not exchange:
            continue

        count = 0
        for record in records:
            try:
                pair = await pair_repo.get_or_create(record.base_token, record.quote_token)
                snap = RateSnapshot(
                    exchange_id=exchange.id,
                    pair_id=pair.id,
                    rate=record.rate,
                    gas_fee=record.gas_fee,
                    commission=record.commission,
                    slippage=record.slippage,
                    captured_at=record.captured_at,
                    is_stale=False,
                )
                snapshots.append(snap)
                count += 1
            except Exception as e:
                logger.warning("record_persist_failed", record=str(record), error=str(e))

        await exchange_repo.mark_success(exchange.id)
        summary[scraper.name] = count

    if snapshots:
        await rate_repo.bulk_create(snapshots)

    logger.info("ingestion_complete", summary=summary, total=sum(summary.values()))
    return summary


async def _seed_exchanges(exchange_repo) -> None:
    """Insert exchange records if they don't exist yet."""
    seeds = [
        {"name": "1inch",           "url": "https://1inch.io",           "scrape_method": "api"},
        {"name": "CoinGecko",       "url": "https://coingecko.com",      "scrape_method": "api"},
        {"name": "DEX Screener",    "url": "https://dexscreener.com",    "scrape_method": "api"},
        {"name": "Odos",            "url": "https://odos.xyz",           "scrape_method": "api"},
        {"name": "CoW Swap",        "url": "https://cow.fi",             "scrape_method": "api"},
        {"name": "CryptoArbitrage", "url": "https://cryptoarbitrage.org", "scrape_method": "scrape"},
    ]
    for seed in seeds:
        existing = await exchange_repo.get_by_name(seed["name"])
        if not existing:
            ex = Exchange(**seed, is_active=True)
            await exchange_repo.create(ex)
