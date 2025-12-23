# Order

Написать сервис «Добавление товара в заказ» который работает по REST-API. Метод должен принимать ID заказа, ID номенклатуры и количество. Если товар уже есть в заказе, его количество должно увеличиваться, а не создаваться новая позиция. Если товара нет в наличии то должна возвращаться соответствующая ошибка. Стек -  любой фреймворк в пределах Python. Git репозиторий, контейнеризация, документация, и прочее — приветствуется.

![db schema](./db_schema.png)

## Sql запросы
в sql_requests.sql

**Quick Start**
- Create and activate a virtualenv:

```bash
python -m venv .venv
source .venv/bin/activate
```


- Add test-db to .env
```
DATABASE_URL=postgresql://user:password@localhost:16432/order_db
```


- Install dependencies:

```bash
poetry install
```

- Run the app locally:

```bash
export PYTHONPATH="$(pwd)"
uvicorn app.main:app --port 8000
```

**Database / Migrations**
- To run migrations:

```bash
docker compose up 
alembic upgrade head
```

**Run tests**

Tests truncate db and setup.
```bash
export PYTHONPATH="$(pwd)"
pytest -q
```

**Project structure (high level)**
- `app/` — FastAPI application package
  - `api/v1/` — route handlers
  - `service/` — logic
  - `models/`, `schemas/`, `db/` — ORM models, pydantic schemas, DB session
- `tests/` — pytest test suite
- `alembic/` — DB migrations

