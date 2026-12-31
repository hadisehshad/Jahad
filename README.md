<div dir="rtl">

# جهاد

پروژه‌ی پایانی جهاد دانشگاهی شریف که یک سامانه‌ی تحت وب برای مدیریت سفارش کتاب است. در این سامانه می‌توان کاربران، کتاب‌ها و سفارش‌ها را ثبت، مشاهده، ویرایش و حذف کرد و هر سفارش مشخص می‌کند کدام کاربر چه کتابی و به چه تعداد سفارش داده است.

**توسعه‌دهنده:** حدیثه شاد  
**استاد:** اکبر عطایی‌فرد  

[![دموی پروژه](docs/demo.gif)](https://github.com/hadisehshad/Jahad/raw/refs/heads/main/docs/demo.mp4)

## امکانات

- مدیریت کاربران، کتاب‌ها و سفارش‌ها از طریق REST API
- معماری لایه‌ای و منظم برای نگهداری و توسعه‌ی آسان
- ذخیره‌ی داده‌ها در PostgreSQL با روابط مشخص بین کاربران، کتاب‌ها و سفارش‌ها
- اعتبارسنجی ورودی‌ها و برگرداندن کدهای وضعیت مناسب، مانند 409 برای داده‌ی تکراری و 422 برای داده‌ی نامعتبر
- پشتیبانی از Idempotency برای جلوگیری از ثبت دوباره‌ی درخواست‌های تکراری ([توضیحات کامل](docs/idempotency.md))
- محافظت CSRF برای فرم‌ها
- مستندات خودکار API و تست‌های خودکار
- اجرای آسان با Docker Compose
- دارای Web UI فارسی

## تکنولوژی‌ها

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
git clone https://github.com/hadisehshad/Jahad.git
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

## اجرا با Docker Compose

<div dir="ltr">

```bash
docker compose up --build
```

</div>

آدرس http://localhost:8000 را باز کنید. مهاجرت‌ها خودکار اجرا می‌شوند.

## مهاجرت پایگاه داده

<div dir="ltr">

```bash
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe the change"
```

</div>

یک مهاجرت اولیه که همه‌ی جدول‌ها را می‌سازد در پروژه قرار دارد.

## کاربران و کتاب‌ها

مسیرهای `/api/users` و `/api/books` همان عملیات سفارش‌ها را دارند و صفحه‌هایشان `/web/users` و `/web/books` است. هر سفارش به `user_id` و `book_id` و هر کتاب به `created_by` (یک کاربر) وصل است.

## Idempotency

درخواست `POST` به `/api/users`، `/api/books` و `/api/orders` هدر اختیاری `Idempotency-Key` را می‌پذیرد. تکرار یک درخواست موفق با همان کلید و همان داده، پاسخ اول را برمی‌گرداند و رکورد جدیدی نمی‌سازد. همان کلید با داده‌ی متفاوت خطای 422 می‌دهد. کلیدها منقضی نمی‌شوند.
([توضیحات کامل را در اینجا بخوانید](docs/idempotency.md))

## کدهای وضعیت

| کد | زمان بازگشت |
|---|---|
| 200 / 201 / 204 | دریافت یا به‌روزرسانی / ایجاد / حذف موفق |
| 404 | رکورد پیدا نشد |
| 409 | ایمیل، کتاب یا سفارش `pending` تکراری، یا حذف رکوردِ در حال استفاده |
| 422 | ورودی نامعتبر، یا شناسه‌ای که وجود ندارد |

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

ابتدا یک کاربر و یک کتاب بسازید.

<div dir="ltr">

```bash
curl -X POST http://localhost:8000/api/orders -H "Content-Type: application/json" \
  -d '{"user_id":1,"book_id":1,"quantity":2,"unit_price":"19.99"}'
curl -X PATCH http://localhost:8000/api/orders/1 -H "Content-Type: application/json" -d '{"status":"paid"}'
curl -X DELETE http://localhost:8000/api/orders/1
```

</div>

## نکته‌ی امنیتی

فرم‌های وب با CSRF Token محافظت می‌شوند. برنامه احراز هویت ندارد؛ پیش از قرار دادن آن روی اینترنت آن را اضافه کنید.

</div>
