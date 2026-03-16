"""Data access layer for price records."""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Price


class PriceRepository:
    """Encapsulates all database operations for Price model."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, ticker: str, price: float, timestamp: datetime) -> Price:
        record = Price(ticker=ticker, price=price, timestamp=timestamp)
        self._session.add(record)
        await self._session.commit()
        return record

    async def get_all_by_ticker(self, ticker: str) -> list[Price]:
        stmt = (
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.timestamp.desc())
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_latest_by_ticker(self, ticker: str) -> Price | None:
        stmt = (
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.timestamp.desc())
            .limit(1)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_ticker_and_date(
        self, ticker: str, date_from: datetime, date_to: datetime
    ) -> list[Price]:
        stmt = (
            select(Price)
            .where(
                Price.ticker == ticker,
                Price.timestamp >= date_from,
                Price.timestamp <= date_to,
            )
            .order_by(Price.timestamp.desc())
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
