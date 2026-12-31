# Jahad

Final project for Sharif Jahad Daneshgahi: a web-based book order management system with a Persian user interface and a REST API.

**Developer:** Hadiseh Shad  
**Instructor:** Akbar Ataeifard

[![Project demo](docs/demo.gif)](https://github.com/hadisehshad/Jahad/raw/refs/heads/main/docs/demo.mp4)

## Features

- Manage users, books and orders
- Registration and login, with two roles: admin and user
- REST API with Bearer tokens, and web pages with cookies and CSRF protection
- Input validation and meaningful status codes
- Idempotency support ([details](docs/idempotency.md))
- Layered architecture, automated tests and Docker Compose setup

**Tech stack:** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, PostgreSQL 17, Alembic, Jinja2, Pytest

## Getting started

```bash
git clone https://github.com/hadisehshad/Jahad.git
cd Jahad
cp .env.example .env
```

Before running the app, set `SECRET_KEY` in `.env`. To generate one:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs tokens; required, at least 32 characters |
| `DATABASE_URL` | Database connection URL; required |
| `APP_NAME` | Title of the API docs |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Database container settings |

### With Docker Compose

```bash
docker compose up --build
```

Migrations run automatically. The app is available at http://localhost:8000.

### Without Docker

You need Python 3.12+ and PostgreSQL 17. First create the database (`sudo -u postgres psql`):

```sql
CREATE USER jahad WITH PASSWORD 'jahad_password';
CREATE DATABASE jahad OWNER jahad;
```

In `DATABASE_URL`, change the host `db` to `localhost`, then run:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn jahad.main:app --reload
```

## Default admin account

- Email: `admin@jahad.ir`
- Password: `12345678`

> **Warning:** This account is for local development only. Change its password before deploying.

## Creating users and changing passwords

The following command creates a new user or changes the password of an existing one. `--admin` makes the user an admin.

```bash
python -m jahad.create_user admin@jahad.ir --admin
# With Docker:
docker compose exec api python -m jahad.create_user admin@jahad.ir --admin
```

Users created by an admin through the web panel or `/api/users` have no password. They cannot log in until one is set with this command.

## Permissions

| Action | User | Admin |
|---|---|---|
| View books | Yes | Yes |
| Add, edit and delete books | No | Yes |
| Manage users | No | Yes |
| View orders | Own only | All |
| Create orders | For themselves, as `pending` | For any user |
| Edit and delete orders | Own `pending` orders only | All |

Order statuses are `pending`, `paid`, `shipped` and `cancelled`. Regular users can cancel their orders only through the API.

The unit price is copied from the book when the order is created and does not change when the book price changes.

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register (`full_name`, `email`, `password` of at least 8 characters) |
| POST | `/api/auth/token` | Get a token (form fields `username` and `password`) |
| GET | `/api/auth/me` | Current user |
| GET, POST | `/api/orders`, `/api/books`, `/api/users` | List and create |
| GET, PUT, PATCH, DELETE | `/api/{orders,books,users}/{id}` | Retrieve, replace, update and delete |
| GET | `/health` | Health check |

List endpoints accept `skip` and `limit` (`limit` is 1 to 100, default 50). Full documentation is at `/docs` and `/redoc`.

### Example requests

Tokens are valid for 8 hours.

```bash
curl -X POST http://localhost:8000/api/auth/token \
  -d "username=admin@jahad.ir&password=12345678"

TOKEN="your access_token"

curl -X POST http://localhost:8000/api/orders \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -H "Idempotency-Key: order-001" \
  -d '{"book_id":1,"quantity":2}'

curl -X PATCH http://localhost:8000/api/orders/1 \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"status":"paid"}'
```

### Idempotency

`POST` requests to `/api/orders`, `/api/books` and `/api/users` accept an optional `Idempotency-Key` header. Repeating a request with the same key and data returns the original response. Reusing the key with different data returns 422. Keys do not expire.

### Status codes

| Code | Meaning |
|---|---|
| 200 / 201 / 204 | Success / Created / Deleted |
| 401 | Not logged in or invalid token |
| 403 | Not allowed, or invalid CSRF token |
| 404 | Record not found (or not yours) |
| 409 | Duplicate data, or deleting a record that is in use |
| 422 | Invalid input or ID |

## Web pages

`/login`, `/register`, `/` (dashboard), `/web/books`, `/web/users` and `/web/orders`

## Database migrations

```bash
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe the change"
```

The migrations, in order: initial tables, book publication year, authentication, and seed data (an admin and five books).

## Tests

```bash
pytest
```

Tests run on in-memory SQLite and need no database server.

## Project structure

```text
src/jahad/
  core/          Settings, database and security
  models/        SQLAlchemy models
  schemas/       Input and output validation
  repositories/  Queries
  services/      Business logic
  routers/       API and HTML pages
  templates/     Templates
  static/        CSS files
migrations/      Alembic migrations
tests/
```
