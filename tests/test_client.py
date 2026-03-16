"""Unit tests for DeribitClient using aioresponses."""
import re

import pytest
from aioresponses import aioresponses

from app.client.deribit import DeribitClient
from app.config import settings

API_URL = re.compile(r"^https://www\.deribit\.com/api/v2/public/get_index_price\?.*$")


class TestDeribitClient:
    @pytest.mark.asyncio
    async def test_get_index_price_btc(self) -> None:
        with aioresponses() as mocked:
            mocked.get(API_URL, payload={"result": {"index_price": 67500.50}})
            client = DeribitClient()
            result = await client.get_index_price("btc_usd")

        assert result.ticker == "btc_usd"
        assert result.price == 67500.50
        assert result.timestamp is not None

    @pytest.mark.asyncio
    async def test_get_index_price_eth(self) -> None:
        with aioresponses() as mocked:
            mocked.get(API_URL, payload={"result": {"index_price": 3200.75}})
            client = DeribitClient()
            result = await client.get_index_price("eth_usd")

        assert result.ticker == "eth_usd"
        assert result.price == 3200.75

    @pytest.mark.asyncio
    async def test_get_all_prices(self) -> None:
        with aioresponses() as mocked:
            mocked.get(API_URL, payload={"result": {"index_price": 67000.0}})
            mocked.get(API_URL, payload={"result": {"index_price": 3200.0}})
            client = DeribitClient()
            results = await client.get_all_prices()

        assert len(results) == 2
        tickers = {r.ticker for r in results}
        assert tickers == {"btc_usd", "eth_usd"}

    @pytest.mark.asyncio
    async def test_get_all_prices_partial_failure(self) -> None:
        with aioresponses() as mocked:
            mocked.get(API_URL, payload={"result": {"index_price": 67000.0}})
            mocked.get(API_URL, status=500)
            client = DeribitClient()
            results = await client.get_all_prices()

        assert len(results) == 1
        assert results[0].ticker == "btc_usd"
