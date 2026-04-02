from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime, timezone
import structlog

logger = structlog.get_logger(__name__)


@dataclass
class RateRecord:
    """Standardised rate record returned by every scraper."""
    exchange_name: str
    base_token: str
    quote_token: str
    rate: float
    gas_fee: float = 0.0        # USD
    commission: float = 0.0     # decimal  e.g. 0.003 = 0.3%
    slippage: float = 0.0       # decimal
    captured_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    raw_data: Optional[dict] = field(default=None, repr=False)

    @property
    def effective_rate(self) -> float:
        return self.rate * (1 - self.commission - self.slippage)

    @property
    def pair_symbol(self) -> str:
        return f"{self.base_token}/{self.quote_token}"


class BaseScraper(ABC):
    """All scrapers inherit from here — enforces a uniform interface."""

    name: str = "base"
    exchange_id: Optional[int] = None  # Populated after DB lookup on startup

    def __init__(self):
        self.log = structlog.get_logger(self.__class__.__name__)

    @abstractmethod
    async def fetch_rates(self) -> List[RateRecord]:
        """Fetch and return a list of RateRecord objects."""
        ...

    async def safe_fetch(self) -> List[RateRecord]:
        """Wrapper that catches exceptions and returns empty list on failure."""
        try:
            records = await self.fetch_rates()
            self.log.info("fetch_success", exchange=self.name, count=len(records))
            return records
        except Exception as exc:
            self.log.error("fetch_failed", exchange=self.name, error=str(exc))
            return []
