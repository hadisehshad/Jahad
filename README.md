# Jahad

## Description
An order management application built with FastAPI, with a REST API and a server-rendered web interface. It is meant for learning: requests flow from router to service to repository to model.

## Features
- Create, read, replace, update and delete orders
- Dashboard, order pages and forms (Jinja2, responsive)
- Validation with Pydantic v2, migrations with Alembic, tests with Pytest

## Technology stack
Python 3.12+, FastAPI, Pydantic v2 and Pydantic Settings, SQLAlchemy 2, PostgreSQL 17, Psycopg 3, Alembic, Jinja2, Uvicorn, Pytest, HTTPX, Docker Compose.

## Project structure
```text
src/jahad/
  core/          settings and database sessions
  models/        SQLAlchemy entities
  schemas/       request and response validation
  repositories/  database queries
  services/      business logic
  routers/       REST API (order.py) and HTML pages (pages.py)
  templates/  static/
migrations/      Alembic revisions
tests/
```

## Prerequisites
Docker with Docker Compose, or Python 3.12+ and PostgreSQL 17.

## Installation
```bash
git clone <your-repository-url> Jahad
cd Jahad
```

## Environment configuration
```bash
cp .env.example .env
```
| Variable | Meaning |
|---|---|
| `APP_NAME` | Title shown in the API docs |
| `DATABASE_URL` | SQLAlchemy database URL |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Used by the database container |

The example password is for local development only. Change it before deploying.

## Running with Docker Compose
```bash
docker compose up --build
```
Open http://localhost:8000. Migrations run automatically.

## Running without Docker
Create the database, then change the host in `DATABASE_URL` from `db` to `localhost`.
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn jahad.main:app --reload
```

## Database migrations
```bash
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe the change"
```
A single initial migration that creates all tables is included.

## Users and books
`users` and `books` have the same endpoints as orders, under `/api/users` and `/api/books`, with pages at `/web/users` and `/web/books`.
An order references `user_id` and `book_id`; a book references `created_by` (a user).

## Idempotency
`POST` on `/api/users`, `/api/books` and `/api/orders` accepts an optional `Idempotency-Key` header. Repeating a successful request with the same key and body returns the first response without creating another record. The same key with a different body returns 422. Keys do not expire.

## Status codes
| Status | When |
|---|---|
| 200 / 201 / 204 | Fetched or updated / created / deleted |
| 404 | Record not found |
| 409 | Duplicate email, book or pending order, or deleting a record in use |
| 422 | Invalid input, or a referenced ID that does not exist |

## API endpoints
| Method | Path | Result |
|---|---|---|
| GET | `/api/orders?skip=0&limit=50` | List orders (limit 1-100) |
| GET | `/api/orders/{order_id}` | One order, or 404 |
| POST | `/api/orders` | 201 with the new order |
| PUT | `/api/orders/{order_id}` | Replace all fields |
| PATCH | `/api/orders/{order_id}` | Change the fields sent |
| DELETE | `/api/orders/{order_id}` | 204, or 404 |
| GET | `/health` | `{"status": "ok"}` |

Docs: `/docs`, `/redoc`, `/openapi.json`.

## Web pages
`/`, `/web/orders`, `/web/orders/new`, `/web/orders/{order_id}`, `/web/orders/{order_id}/edit`

## Running tests
```bash
pytest
```
Tests use in-memory SQLite and need no database server.

## Example requests
Create a user and a book first.
```bash
curl -X POST http://localhost:8000/api/orders -H "Content-Type: application/json" \
  -d '{"user_id":1,"book_id":1,"quantity":2,"unit_price":"19.99"}'
curl -X PATCH http://localhost:8000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"paid"}'
curl -X DELETE http://localhost:8000/api/orders/1
```

## Security note
Web forms are protected with a CSRF token. There is no authentication, so add it before exposing the app to the internet. The web interface is in Persian (right-to-left).

## License
MIT. Add a `LICENSE` file with your name before publishing.
