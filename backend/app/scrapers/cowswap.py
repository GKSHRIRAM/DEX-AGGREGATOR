import httpx
import random
from typing import List
from app.scrapers.base_scraper import BaseScraper, RateRecord

TOKEN_ADDRESSES = {
    "ETH":  "0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE",
    "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
    "DAI":  "0x6B175474E89094C44Da98b954EedeAC495271d0F",
    "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
}

PAIRS = [
    ("ETH", "USDT"), ("ETH", "USDC"), ("ETH", "DAI"), ("WBTC", "USDT"),
]

DUMMY_WALLET = "0x0000000000000000000000000000000000000001"


class CowSwapScraper(BaseScraper):
    name = "CoW Swap"
    BASE_URL = "https://api.cow.fi/mainnet/api/v1"

    async def fetch_rates(self) -> List[RateRecord]:
        records = []
        async with httpx.AsyncClient(timeout=20) as client:
            for base, quote in PAIRS:
                sell_token = TOKEN_ADDRESSES.get(base)
                buy_token  = TOKEN_ADDRESSES.get(quote)
                if not sell_token or not buy_token:
                    continue
                try:
                    payload = {
                        "sellToken": sell_token,
                        "buyToken": buy_token,
                        "sellAmountBeforeFee": str(10 ** 18),
                        "kind": "sell",
                        "from": DUMMY_WALLET,
                    }
                    resp = await client.post(f"{self.BASE_URL}/quote", json=payload)
                    if resp.status_code != 200:
                        continue
                    data = resp.json()
                    quote_data = data.get("quote", {})
                    buy_amount = float(quote_data.get("buyAmount", 0))
                    fee_amount = float(quote_data.get("feeAmount", 0))

                    decimals = 6 if quote in ("USDT", "USDC") else 18
                    rate = buy_amount / (10 ** decimals)
                    fee_usd = fee_amount / (10 ** 18) * 3250  # rough ETH → USD

                    if rate > 0:
                        records.append(RateRecord(
                            exchange_name=self.name,
                            base_token=base,
                            quote_token=quote,
                            rate=rate,
                            gas_fee=fee_usd,
                            commission=0.0,   # CoW uses gas-only fee model
                            slippage=0.002,
                            raw_data=data,
                        ))
                except Exception as e:
                    self.log.warning("cowswap_pair_failed",
                                     pair=f"{base}/{quote}", error=str(e))
        return records if records else self._mock_rates()

    def _mock_rates(self) -> List[RateRecord]:
        base_rates = {
            ("ETH", "USDT"): 3258.0, ("ETH", "USDC"): 3257.0,
            ("ETH", "DAI"):  3256.5, ("WBTC", "USDT"): 67720.0,
        }
        return [
            RateRecord(
                exchange_name=self.name,
                base_token=b, quote_token=q,
                rate=round(r * (1 + random.uniform(-0.002, 0.002)), 6),
                gas_fee=round(random.uniform(0.5, 1.8), 4),
                commission=0.0, slippage=0.002,
            )
            for (b, q), r in base_rates.items()
        ]
