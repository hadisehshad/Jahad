<div dir="rtl">

# جهاد

> این پروژه به‌عنوان پروژه‌ی پایانی جهاد دانشگاهی شریف ساخته شده است.

## توضیحات

برنامه‌ی مدیریت سفارش که با FastAPI ساخته شده و یک REST API و یک رابط وب رندرشده در سمت سرور دارد. هدف آن آموزش است: هر درخواست از router به service، سپس به repository و در نهایت به model می‌رسد.

## امکانات

- ایجاد، مشاهده، جایگزینی، به‌روزرسانی و حذف سفارش‌ها
- داشبورد، صفحه‌ها و فرم‌های سفارش (Jinja2 و واکنش‌گرا)
- اعتبارسنجی با Pydantic v2، مهاجرت پایگاه داده با Alembic و تست با Pytest

## فناوری‌ها

Python 3.12+، FastAPI، Pydantic v2 و Pydantic Settings، SQLAlchemy 2، PostgreSQL 17، Psycopg 3، Alembic، Jinja2، Uvicorn، Pytest، HTTPX و Docker Compose.

## ساختار پروژه

<div dir="ltr">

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

</div>

## پیش‌نیازها

Docker به همراه Docker Compose، یا Python 3.12+ و PostgreSQL 17.

## نصب

<div dir="ltr">

```bash
git clone <your-repository-url> Jahad
cd Jahad
```

</div>

## تنظیمات محیط

<div dir="ltr">

```bash
cp .env.example .env
```

</div>

| متغیر | کاربرد |
|---|---|
| `APP_NAME` | عنوانی که در مستندات API نمایش داده می‌شود |
| `DATABASE_URL` | آدرس پایگاه داده برای SQLAlchemy |
| `POSTGRES_DB`، `POSTGRES_USER`، `POSTGRES_PASSWORD` | مورد استفاده‌ی کانتینر پایگاه داده |

رمز نمونه فقط برای توسعه‌ی محلی است. پیش از استقرار آن را تغییر دهید.

## اجرا با Docker Compose

<div dir="ltr">

```bash
docker compose up --build
```

</div>

آدرس http://localhost:8000 را باز کنید. مهاجرت‌ها خودکار اجرا می‌شوند.

## اجرا بدون Docker

پایگاه داده را بسازید، سپس میزبان را در `DATABASE_URL` از `db` به `localhost` تغییر دهید.

<div dir="ltr">

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn jahad.main:app --reload
```

</div>

## مهاجرت پایگاه داده

<div dir="ltr">

```bash
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe the change"
```

</div>

مهاجرت اولیه‌ی جدول `orders` از قبل در پروژه قرار دارد.

## مسیرهای API

| متد | مسیر | نتیجه |
|---|---|---|
| GET | `/api/orders?skip=0&limit=50` | فهرست سفارش‌ها (limit از ۱ تا ۱۰۰) |
| GET | `/api/orders/{order_id}` | یک سفارش، یا خطای 404 |
| POST | `/api/orders` | کد 201 به همراه سفارش جدید |
| PUT | `/api/orders/{order_id}` | جایگزینی همه‌ی فیلدها |
| PATCH | `/api/orders/{order_id}` | تغییر فیلدهای ارسال‌شده |
| DELETE | `/api/orders/{order_id}` | کد 204، یا خطای 404 |
| GET | `/health` | `{"status": "ok"}` |

مستندات: `/docs`، `/redoc` و `/openapi.json`.

## صفحه‌های وب

- `/`
- `/web/orders`
- `/web/orders/new`
- `/web/orders/{order_id}`
- `/web/orders/{order_id}/edit`

## اجرای تست‌ها

<div dir="ltr">

```bash
pytest
```

</div>

تست‌ها از SQLite درون‌حافظه‌ای استفاده می‌کنند و به سرور پایگاه داده نیاز ندارند.

## نمونه‌ی درخواست‌ها

<div dir="ltr">

```bash
curl -X POST http://localhost:8000/api/orders -H "Content-Type: application/json" \
  -d '{"customer_name":"Sara Ahmadi","product_name":"Keyboard","quantity":2,"unit_price":"19.99"}'
curl -X PATCH http://localhost:8000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"paid"}'
curl -X DELETE http://localhost:8000/api/orders/1
```

</div>

## نکته‌ی امنیتی

برنامه احراز هویت و محافظت در برابر CSRF ندارد. پیش از قرار دادن آن روی اینترنت، هر دو را اضافه کنید.

## مجوز

MIT. پیش از انتشار، یک فایل `LICENSE` با نام خودتان اضافه کنید.

</div>