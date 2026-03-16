from celery import Celery

from app.config import settings

celery = Celery(
    "deribit_tracker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery.conf.beat_schedule = {
    "fetch-prices-every-minute": {
        "task": "app.tasks.fetch.fetch_prices",
        "schedule": settings.FETCH_INTERVAL_SECONDS,
    },
}
celery.conf.timezone = "UTC"
