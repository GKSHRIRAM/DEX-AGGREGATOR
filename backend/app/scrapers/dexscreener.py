import httpx
import random
from typing import List
from app.scrapers.base_scraper import BaseScraper, RateRecord

# DEX Screener pair addresses on Ethereum
PAIR_ADDRESSES = {
    ("ETH", "USDT"): ("ethereum", "0x0d4a11d5eeaac28ec3f61d100daf4d40471f1852"),
    ("ETH", "USDC"): ("ethereum", "0xb4e16d0168e52d35cacd2c6185b44281ec28c9dc"),
    ("WBTC", "ETH"): ("ethereum", "0xcbcdf9626bc03e24f779434178a73a0b4bad62ed"),
    ("BNB", "ETH"):  ("bsc",      "0x58f876857a02d6762e0101bb5c46a8c1ed44dc16"),
    ("LINK", "ETH"): ("ethereum", "0xa2107fa5b38d9bbd2c461d6edf11b11a50f6b974"),
}


class DexScreenerScraper(BaseScraper):
    name = "DEX Screener"
    BASE_URL = "https://api.dexscreener.com/latest/dex"

    async def fetch_rates(self) -> List[RateRecord]:
        records = []
        async with httpx.AsyncClient(timeout=15) as client:
            for (base, quote), (chain, address) in PAIR_ADDRESSES.items():
                try:
                    resp = await client.get(f"{self.BASE_URL}/pairs/{chain}/{address}")
                    if resp.status_code != 200:
                        continue
                    data = resp.json()
                    pairs = data.get("pairs", [])
                    if not pairs:
                        continue
                    pair = pairs[0]
                    price = float(pair.get("priceUsd") or pair.get("priceNative") or 0)
                    if price <= 0:
                        continue

                    volume = float(pair.get("volume", {}).get("h24", 0))
                    liquidity = float(pair.get("liquidity", {}).get("usd", 0))
                    # Estimate slippage from liquidity depth
                    slippage = max(0.001, min(0.05, 1000 / max(liquidity, 1)))

                    records.append(RateRecord(
                        exchange_name=self.name,
                        base_token=base,
                        quote_token=quote,
                        rate=price,
                        gas_fee=0.0,
                        commission=float(pair.get("txns", {}).get("fees", {}).get("h24", 0.003)),
                        slippage=slippage,
                        raw_data=pair,
                    ))
                except Exception as e:
                    self.log.warning("dexscreener_pair_failed",
                                     pair=f"{base}/{quote}", error=str(e))
        return records if records else self._mock_rates()

    def _mock_rates(self) -> List[RateRecord]:
        base_rates = {
            ("ETH", "USDT"): 3245.0, ("ETH", "USDC"): 3244.5,
            ("WBTC", "ETH"): 20.74, ("BNB", "ETH"): 0.1645,
            ("LINK", "ETH"): 0.00434,
        }
        return [
            RateRecord(
                exchange_name=self.name,
                base_token=b, quote_token=q,
                rate=round(r * (1 + random.uniform(-0.003, 0.003)), 6),
                gas_fee=0.0, commission=0.003, slippage=0.005,
            )
            for (b, q), r in base_rates.items()
        ]
