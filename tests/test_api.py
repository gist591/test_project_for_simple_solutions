"""API endpoint tests with dependency override."""
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.db.models import Price
from app.db.session import get_session
from app.main import app


def _make_price(ticker: str = "btc_usd", price: float = 50000.0) -> Price:
    return Price(
        id=uuid4(),
        ticker=ticker,
        price=price,
        timestamp=datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc),
    )


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    mock_session = AsyncMock()

    async def override_session():
        yield mock_session

    app.dependency_overrides[get_session] = override_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        c._mock_session = mock_session  # type: ignore[attr-defined]
        yield c
    app.dependency_overrides.clear()


class TestHealth:
    @pytest.mark.asyncio
    async def test_ok(self, client: AsyncClient) -> None:
        assert (await client.get("/health")).status_code == 200


class TestGetAllPrices:
    @pytest.mark.asyncio
    async def test_valid_ticker(self, client: AsyncClient) -> None:
        prices = [_make_price(), _make_price(price=51000.0)]
        result_mock = MagicMock()
        result_mock.scalars.return_value.all.return_value = prices
        client._mock_session.execute.return_value = result_mock  # type: ignore[attr-defined]

        r = await client.get("/api/v1/prices/all", params={"ticker": "btc_usd"})
        assert r.status_code == 200
        assert len(r.json()) == 2

    @pytest.mark.asyncio
    async def test_invalid_ticker(self, client: AsyncClient) -> None:
        r = await client.get("/api/v1/prices/all", params={"ticker": "doge_usd"})
        assert r.status_code == 400

    @pytest.mark.asyncio
    async def test_missing_ticker(self, client: AsyncClient) -> None:
        r = await client.get("/api/v1/prices/all")
        assert r.status_code == 422


class TestGetLatestPrice:
    @pytest.mark.asyncio
    async def test_found(self, client: AsyncClient) -> None:
        result_mock = MagicMock()
        result_mock.scalar_one_or_none.return_value = _make_price()
        client._mock_session.execute.return_value = result_mock  # type: ignore[attr-defined]

        r = await client.get("/api/v1/prices/latest", params={"ticker": "btc_usd"})
        assert r.status_code == 200
        assert r.json()["ticker"] == "btc_usd"

    @pytest.mark.asyncio
    async def test_not_found(self, client: AsyncClient) -> None:
        result_mock = MagicMock()
        result_mock.scalar_one_or_none.return_value = None
        client._mock_session.execute.return_value = result_mock  # type: ignore[attr-defined]

        r = await client.get("/api/v1/prices/latest", params={"ticker": "btc_usd"})
        assert r.status_code == 404


class TestGetPricesByDate:
    @pytest.mark.asyncio
    async def test_valid_range(self, client: AsyncClient) -> None:
        result_mock = MagicMock()
        result_mock.scalars.return_value.all.return_value = [_make_price()]
        client._mock_session.execute.return_value = result_mock  # type: ignore[attr-defined]

        r = await client.get("/api/v1/prices/filter", params={
            "ticker": "btc_usd",
            "date_from": "2024-06-01T00:00:00Z",
            "date_to": "2024-06-30T23:59:59Z",
        })
        assert r.status_code == 200
        assert len(r.json()) == 1

    @pytest.mark.asyncio
    async def test_invalid_date_range(self, client: AsyncClient) -> None:
        r = await client.get("/api/v1/prices/filter", params={
            "ticker": "btc_usd",
            "date_from": "2024-06-30T00:00:00Z",
            "date_to": "2024-06-01T00:00:00Z",
        })
        assert r.status_code == 400
