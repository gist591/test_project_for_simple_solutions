"""Celery task: fetch prices from Deribit and store in DB."""
import asyncio
import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.client.deribit import DeribitClient
from app.config import settings
from app.db.models import Price
from app.tasks.celery_app import celery

logger = logging.getLogger(__name__)

sync_engine = create_engine(settings.DATABASE_URL_SYNC)
SyncSession = sessionmaker(sync_engine)


def _save_prices_sync(prices: list[dict]) -> None:
    """Save fetched prices using synchronous SQLAlchemy (Celery workers are sync)."""
    with SyncSession() as session:
        for p in prices:
            record = Price(ticker=p["ticker"], price=p["price"], timestamp=p["timestamp"])
            session.add(record)
        session.commit()
    logger.info("Saved %d price records", len(prices))


async def _fetch_all() -> list[dict]:
    """Async fetch from Deribit."""
    client = DeribitClient()
    index_prices = await client.get_all_prices()
    return [
        {"ticker": p.ticker, "price": p.price, "timestamp": p.timestamp}
        for p in index_prices
    ]


@celery.task(name="app.tasks.fetch.fetch_prices")
def fetch_prices() -> None:
    """Periodic task: fetch current prices and save to DB."""
    prices = asyncio.run(_fetch_all())
    if prices:
        _save_prices_sync(prices)
