import httpx
from typing import List
from config import settings
from app.scrapers.base_scraper import BaseScraper, RateRecord

# Token addresses on Ethereum mainnet
TOKEN_ADDRESSES = {
    "ETH":  "0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE",
    "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
    "DAI":  "0x6B175474E89094C44Da98b954EedeAC495271d0F",
    "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
    "DOGE": "0x4206931337dc273a630d328dA6441786BfaD668f",
    "BNB":  "0xB8c77482e45F1F44dE1745F52C74426C631bDD52",
    "LINK": "0x514910771AF9Ca656af840dff83E8264EcF986CA",
}

PAIRS = [
    ("ETH", "USDT"), ("ETH", "USDC"), ("ETH", "DAI"),
    ("WBTC", "USDT"), ("WBTC", "ETH"),
    ("BNB", "ETH"), ("LINK", "ETH"),
]

CHAIN_ID = 1  # Ethereum mainnet


class OneInchScraper(BaseScraper):
    name = "1inch"
    BASE_URL = "https://api.1inch.dev/swap/v6.0"

    async def fetch_rates(self) -> List[RateRecord]:
        if not settings.ONEINCH_API_KEY:
            return self._mock_rates()

        headers = {"Authorization": f"Bearer {settings.ONEINCH_API_KEY}"}
        records = []

        async with httpx.AsyncClient(timeout=15) as client:
            for base, quote in PAIRS:
                src = TOKEN_ADDRESSES.get(base)
                dst = TOKEN_ADDRESSES.get(quote)
                if not src or not dst:
                    continue
                try:
                    # Use 1 unit in wei (18 decimals)
                    amount = str(10 ** 18)
                    resp = await client.get(
                        f"{self.BASE_URL}/{CHAIN_ID}/quote",
                        params={"src": src, "dst": dst, "amount": amount},
                        headers=headers,
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        dst_amount = float(data.get("dstAmount", 0)) / (10 ** 6)  # USDT has 6 decimals
                        gas = float(data.get("gas", 0)) * 2e-9  # rough gas USD
                        records.append(RateRecord(
                            exchange_name=self.name,
                            base_token=base,
                            quote_token=quote,
                            rate=dst_amount,
                            gas_fee=gas,
                            commission=0.0,
                            slippage=0.003,
                            raw_data=data,
                        ))
                except Exception as e:
                    self.log.warning("pair_fetch_failed", pair=f"{base}/{quote}", error=str(e))

        return records or self._mock_rates()

    def _mock_rates(self) -> List[RateRecord]:
        import random
        base_rates = {
            ("ETH", "USDT"): 3250.0, ("ETH", "USDC"): 3248.5, ("ETH", "DAI"): 3247.0,
            ("WBTC", "USDT"): 67500.0, ("WBTC", "ETH"): 20.76,
            ("BNB", "ETH"): 0.165, ("LINK", "ETH"): 0.00435,
        }
        return [
            RateRecord(
                exchange_name=self.name,
                base_token=b, quote_token=q,
                rate=round(r * (1 + random.uniform(-0.002, 0.002)), 6),
                gas_fee=round(random.uniform(1.5, 4.0), 4),
                commission=0.0, slippage=0.003,
            )
            for (b, q), r in base_rates.items()
        ]
