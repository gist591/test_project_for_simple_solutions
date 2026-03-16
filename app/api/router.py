"""API endpoints for querying stored price data."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import PriceResponse
from app.db.repository import PriceRepository
from app.db.session import get_session

router = APIRouter(prefix="/prices", tags=["Prices"])

VALID_TICKERS = {"btc_usd", "eth_usd"}


def _validate_ticker(ticker: str) -> str:
    if ticker not in VALID_TICKERS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid ticker: '{ticker}'. Must be one of: {', '.join(sorted(VALID_TICKERS))}",
        )
    return ticker


@router.get("/all", response_model=list[PriceResponse])
async def get_all_prices(
    ticker: str = Query(..., description="Currency ticker (btc_usd or eth_usd)"),
    session: AsyncSession = Depends(get_session),
) -> list[PriceResponse]:
    """Get all stored price records for the specified ticker."""
    _validate_ticker(ticker)
    repo = PriceRepository(session)
    records = await repo.get_all_by_ticker(ticker)
    return [PriceResponse.model_validate(r) for r in records]


@router.get("/latest", response_model=PriceResponse)
async def get_latest_price(
    ticker: str = Query(..., description="Currency ticker (btc_usd or eth_usd)"),
    session: AsyncSession = Depends(get_session),
) -> PriceResponse:
    """Get the most recent price for the specified ticker."""
    _validate_ticker(ticker)
    repo = PriceRepository(session)
    record = await repo.get_latest_by_ticker(ticker)
    if not record:
        raise HTTPException(status_code=404, detail=f"No data found for ticker: {ticker}")
    return PriceResponse.model_validate(record)


@router.get("/filter", response_model=list[PriceResponse])
async def get_prices_by_date(
    ticker: str = Query(..., description="Currency ticker (btc_usd or eth_usd)"),
    date_from: datetime = Query(..., description="Start datetime (ISO 8601)"),
    date_to: datetime = Query(..., description="End datetime (ISO 8601)"),
    session: AsyncSession = Depends(get_session),
) -> list[PriceResponse]:
    """Get price records for the specified ticker within a date range."""
    _validate_ticker(ticker)
    if date_from > date_to:
        raise HTTPException(status_code=400, detail="date_from must be before date_to")
    repo = PriceRepository(session)
    records = await repo.get_by_ticker_and_date(ticker, date_from, date_to)
    return [PriceResponse.model_validate(r) for r in records]
