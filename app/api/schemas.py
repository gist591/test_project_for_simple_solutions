"""Pydantic schemas for API responses."""
import uuid
from datetime import datetime

from pydantic import BaseModel


class PriceResponse(BaseModel):
    id: uuid.UUID
    ticker: str
    price: float
    timestamp: datetime

    model_config = {"from_attributes": True}
