"""Async client for Deribit public API."""
import logging
from dataclasses import dataclass
from datetime import datetime, timezone

import aiohttp

from app.config import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class IndexPrice:
    """Parsed index price response."""

    ticker: str
    price: float
    timestamp: datetime


class DeribitClient:
    """Fetches index prices from Deribit exchange via public API."""

    def __init__(self, base_url: str = settings.DERIBIT_BASE_URL) -> None:
        self._base_url = base_url

    async def get_index_price(self, currency: str) -> IndexPrice:
        """Fetch current index price for a given currency (e.g. 'btc_usd')."""
        url = f"{self._base_url}/public/get_index_price"
        params = {"index_name": currency}

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()

        result = data["result"]
        return IndexPrice(
            ticker=currency,
            price=result["index_price"],
            timestamp=datetime.now(timezone.utc),
        )

    async def get_all_prices(self) -> list[IndexPrice]:
        """Fetch index prices for all configured tickers."""
        prices: list[IndexPrice] = []
        for ticker in settings.TICKERS:
            try:
                price = await self.get_index_price(ticker)
                prices.append(price)
                logger.info("Fetched %s: %.2f", ticker, price.price)
            except Exception:
                logger.exception("Failed to fetch %s", ticker)
        return prices
