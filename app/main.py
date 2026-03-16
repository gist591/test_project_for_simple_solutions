from fastapi import FastAPI

from app.api.router import router

app = FastAPI(
    title="Deribit Price Tracker",
    description="Tracks BTC/USD and ETH/USD index prices from Deribit exchange.",
    version="1.0.0",
)

app.include_router(router, prefix="/api/v1")


@app.get("/health", tags=["System"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
