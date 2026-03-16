from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://tracker:tracker@localhost:5432/deribit"
    DATABASE_URL_SYNC: str = "postgresql://tracker:tracker@localhost:5432/deribit"
    REDIS_URL: str = "redis://localhost:6379/0"

    DERIBIT_BASE_URL: str = "https://www.deribit.com/api/v2"
    FETCH_INTERVAL_SECONDS: int = 60

    TICKERS: list[str] = ["btc_usd", "eth_usd"]

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
