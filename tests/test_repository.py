"""Unit tests for PriceRepository."""
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.db.models import Price
from app.db.repository import PriceRepository


@pytest.fixture
def session() -> AsyncMock:
    s = AsyncMock()
    s.add = MagicMock()
    return s


class TestPriceRepository:
    @pytest.mark.asyncio
    async def test_save_adds_and_commits(self, session: AsyncMock) -> None:
        repo = PriceRepository(session)
        now = datetime.now(timezone.utc)

        await repo.save("btc_usd", 50000.0, now)

        session.add.assert_called_once()
        session.commit.assert_awaited_once()
        saved: Price = session.add.call_args[0][0]
        assert saved.ticker == "btc_usd"
        assert saved.price == 50000.0

    @pytest.mark.asyncio
    async def test_get_all_by_ticker(self, session: AsyncMock) -> None:
        prices = [MagicMock(), MagicMock()]
        result_mock = MagicMock()
        result_mock.scalars.return_value.all.return_value = prices
        session.execute.return_value = result_mock

        repo = PriceRepository(session)
        result = await repo.get_all_by_ticker("btc_usd")

        assert len(result) == 2
        session.execute.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_get_latest_found(self, session: AsyncMock) -> None:
        price_mock = MagicMock(spec=Price)
        result_mock = MagicMock()
        result_mock.scalar_one_or_none.return_value = price_mock
        session.execute.return_value = result_mock

        repo = PriceRepository(session)
        result = await repo.get_latest_by_ticker("btc_usd")

        assert result is price_mock

    @pytest.mark.asyncio
    async def test_get_latest_not_found(self, session: AsyncMock) -> None:
        result_mock = MagicMock()
        result_mock.scalar_one_or_none.return_value = None
        session.execute.return_value = result_mock

        repo = PriceRepository(session)
        result = await repo.get_latest_by_ticker("btc_usd")

        assert result is None

    @pytest.mark.asyncio
    async def test_get_by_date_range(self, session: AsyncMock) -> None:
        result_mock = MagicMock()
        result_mock.scalars.return_value.all.return_value = [MagicMock()]
        session.execute.return_value = result_mock

        repo = PriceRepository(session)
        now = datetime.now(timezone.utc)
        result = await repo.get_by_ticker_and_date("btc_usd", now, now)

        assert len(result) == 1
