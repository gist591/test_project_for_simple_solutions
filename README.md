# Deribit Price Tracker

Сервис для отслеживания индексных цен BTC/USD и ETH/USD с биржи Deribit.

Celery Beat каждую минуту запрашивает текущие цены через Deribit API и сохраняет в PostgreSQL. FastAPI предоставляет REST API для доступа к сохранённым данным.

## Запуск

```bash
docker compose up -d --build
# API → http://localhost:8000/docs
```

Через ~1 минуту после запуска появятся первые данные. Проверить:
```bash
curl "http://localhost:8000/api/v1/prices/latest?ticker=btc_usd"
```

## API

| Method | Endpoint | Query params | Описание |
|--------|----------|-------------|----------|
| GET | `/api/v1/prices/all` | `ticker` | Все записи по тикеру |
| GET | `/api/v1/prices/latest` | `ticker` | Последняя цена |
| GET | `/api/v1/prices/filter` | `ticker`, `date_from`, `date_to` | Цены в диапазоне дат |

`ticker` обязателен для всех методов. Допустимые значения: `btc_usd`, `eth_usd`.

Примеры:
```bash
# Все записи BTC
curl "http://localhost:8000/api/v1/prices/all?ticker=btc_usd"

# Последняя цена ETH
curl "http://localhost:8000/api/v1/prices/latest?ticker=eth_usd"

# BTC за период
curl "http://localhost:8000/api/v1/prices/filter?ticker=btc_usd&date_from=2024-06-01T00:00:00Z&date_to=2024-06-30T23:59:59Z"
```

## Тесты

```bash
pip install -r requirements-dev.txt
pytest --cov=app --cov-report=term-missing
```

## Архитектура

```
app/
├── main.py              # FastAPI application
├── config.py            # Settings from env
├── api/
│   ├── router.py        # GET endpoints
│   └── schemas.py       # Pydantic response models
├── client/
│   └── deribit.py       # Async Deribit API client (aiohttp)
├── db/
│   ├── models.py        # SQLAlchemy ORM
│   ├── session.py       # Async session factory
│   └── repository.py    # Data access layer
└── tasks/
    ├── celery_app.py    # Celery + Beat config
    └── fetch.py         # Periodic fetch task
```

## Design Decisions

**Почему Repository pattern?**
`PriceRepository` инкапсулирует все SQL-запросы. Роутеры не знают про SQLAlchemy — работают через репозиторий. Это упрощает тестирование (можно подменить сессию через mock) и замену БД в будущем.

**Почему aiohttp, а не requests?**
Deribit API вызывается из async-контекста. `aiohttp` не блокирует event loop, в отличие от `requests`. В Celery-задаче async-код запускается через `asyncio.run()` — Celery worker синхронный, но сам HTTP-запрос выполняется неблокирующе.

**Почему sync SQLAlchemy в Celery?**
Celery workers работают в sync-режиме. Использовать async session внутри sync worker — добавлять лишнюю сложность без выигрыша. Для FastAPI — async session (`asyncpg`), для Celery — sync session (`psycopg2`). Обе работают с одной БД.

**Почему composite index (ticker, timestamp)?**
Все три API-метода фильтруют по `ticker` и сортируют/фильтруют по `timestamp`. Составной индекс покрывает эти запросы без дополнительного обращения к таблице.

**Почему отдельные контейнеры для worker и beat?**
Celery рекомендует разделять worker (выполняет задачи) и beat (планировщик). При масштабировании можно добавить worker'ов, не дублируя beat (иначе задачи будут запускаться несколько раз).

**Почему Pydantic-схема отдельно от ORM-модели?**
ORM-модель (`Price`) — маппинг на таблицу. Pydantic-схема (`PriceResponse`) — контракт HTTP API. Они могут расходиться: в API может понадобиться другой формат дат, дополнительные/исключённые поля.
