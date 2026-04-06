from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseScraper(ABC):
    def __init__(self, exchange_id: int, exchange_name: str):
        self.exchange_id = exchange_id
        self.exchange_name = exchange_name

    @abstractmethod
    async def fetch_rates(self, token_pairs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Fetch current rates for a list of token pairs.
        Expected return format:
        [
            {
                "pair_id": int,
                "rate": float,
                "gas_fee": float,
                "commission": float,
                "slippage": float
            },
            ...
        ]
        """
        pass
