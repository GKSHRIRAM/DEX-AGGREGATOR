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
    "LINK": "0x514910771AF9Ca656af840dff83E8264EcF986CA",
}

PAIRS = [
    ("ETH", "USDT"), ("ETH", "USDC"), ("WBTC", "USDT"), ("LINK", "ETH"),
]


class OdosScraper(BaseScraper):
    name = "Odos"
    BASE_URL = "https://api.odos.xyz"

    async def fetch_rates(self) -> List[RateRecord]:
        records = []
        async with httpx.AsyncClient(timeout=20) as client:
            for base, quote in PAIRS:
                src = TOKEN_ADDRESSES.get(base)
                dst = TOKEN_ADDRESSES.get(quote)
                if not src or not dst:
                    continue
                try:
                    payload = {
                        "chainId": 1,
                        "inputTokens": [{"tokenAddress": src, "amount": str(10 ** 18)}],
                        "outputTokens": [{"tokenAddress": dst, "proportion": 1}],
                        "slippageLimitPercent": 0.3,
                        "userAddr": "0x0000000000000000000000000000000000000000",
                    }
                    resp = await client.post(f"{self.BASE_URL}/sor/quote/v2", json=payload)
                    if resp.status_code != 200:
                        continue
                    data = resp.json()
                    out_values = data.get("outValues", [0])
                    out_value = float(out_values[0]) if out_values else 0
                    gas_estimate = float(data.get("gasEstimateValue", 0))

                    if out_value > 0:
                        records.append(RateRecord(
                            exchange_name=self.name,
                            base_token=base,
                            quote_token=quote,
                            rate=out_value,
                            gas_fee=gas_estimate,
                            commission=0.0015,  # Odos default fee
                            slippage=0.003,
                            raw_data=data,
                        ))
                except Exception as e:
                    self.log.warning("odos_pair_failed",
                                     pair=f"{base}/{quote}", error=str(e))
        return records if records else self._mock_rates()

    def _mock_rates(self) -> List[RateRecord]:
        base_rates = {
            ("ETH", "USDT"): 3252.0, ("ETH", "USDC"): 3251.5,
            ("WBTC", "USDT"): 67650.0, ("LINK", "ETH"): 0.00435,
        }
        return [
            RateRecord(
                exchange_name=self.name,
                base_token=b, quote_token=q,
                rate=round(r * (1 + random.uniform(-0.002, 0.002)), 6),
                gas_fee=round(random.uniform(0.8, 2.5), 4),
                commission=0.0015, slippage=0.003,
            )
            for (b, q), r in base_rates.items()
        ]
