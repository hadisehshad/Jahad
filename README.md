# جهاد

پروژه‌ی پایانی جهاد دانشگاهی شریف: سامانه‌ی تحت وب مدیریت سفارش کتاب با رابط کاربری فارسی و REST API.

**توسعه‌دهنده:** حدیثه شاد  
**استاد:** اکبر عطایی‌فرد

[![دموی پروژه](docs/demo.gif)](https://github.com/hadisehshad/Jahad/raw/refs/heads/main/docs/demo.mp4)

## امکانات

- مدیریت کاربران، کتاب‌ها و سفارش‌ها
- ثبت‌نام و ورود، با دو نقش «ادمین» و «کاربر»
- REST API با توکن Bearer و صفحه‌های وب با کوکی و محافظت CSRF
- اعتبارسنجی ورودی‌ها و کدهای وضعیت مناسب
- پشتیبانی از Idempotency ([توضیحات](docs/idempotency.md))
- معماری لایه‌ای، تست خودکار و اجرا با Docker Compose

**تکنولوژی‌ها:** Python 3.12+، FastAPI، Pydantic v2، SQLAlchemy 2، PostgreSQL 17، Alembic، Jinja2، Pytest

## راه‌اندازی

```bash
git clone https://github.com/hadisehshad/Jahad.git
cd Jahad
cp .env.example .env
```

پیش از اجرا، مقدار `SECRET_KEY` را در `.env` قرار دهید. برای ساختن آن:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

| متغیر | کاربرد |
|---|---|
| `SECRET_KEY` | امضای توکن‌ها؛ اجباری و حداقل ۳۲ کاراکتر |
| `DATABASE_URL` | آدرس پایگاه داده؛ اجباری |
| `APP_NAME` | عنوان مستندات API |
| `POSTGRES_DB`، `POSTGRES_USER`، `POSTGRES_PASSWORD` | تنظیمات کانتینر پایگاه داده |

### با Docker Compose

```bash
docker compose up --build
```

مهاجرت‌ها خودکار اجرا می‌شوند. برنامه در http://localhost:8000 در دسترس است.

### بدون Docker

به Python 3.12+ و PostgreSQL 17 نیاز دارید. ابتدا دیتابیس را بسازید (`sudo -u postgres psql`):

```sql
CREATE USER jahad WITH PASSWORD 'jahad_password';
CREATE DATABASE jahad OWNER jahad;
```

در `DATABASE_URL` میزبان `db` را به `localhost` تغییر دهید و سپس:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn jahad.main:app --reload
```

## حساب ادمین پیش‌فرض

- ایمیل: `admin@jahad.ir`
- رمز: `12345678`

> **هشدار:** این حساب فقط برای توسعه‌ی محلی است. پیش از استقرار، رمز آن را عوض کنید.

## ساخت کاربر و تغییر رمز

دستور زیر کاربر جدید می‌سازد یا رمز کاربر موجود را تغییر می‌دهد. با `--admin` کاربر ادمین می‌شود.

```bash
python -m jahad.create_user admin@jahad.ir --admin
# با Docker:
docker compose exec api python -m jahad.create_user admin@jahad.ir --admin
```

کاربری که ادمین از پنل یا `/api/users` می‌سازد رمز ندارد. تا وقتی با این دستور رمز نگیرد نمی‌تواند وارد شود.

## سطح دسترسی

| عملیات | کاربر | ادمین |
|---|---|---|
| دیدن کتاب‌ها | بله | بله |
| افزودن، ویرایش و حذف کتاب | خیر | بله |
| مدیریت کاربران | خیر | بله |
| دیدن سفارش‌ها | فقط خودش | همه |
| ثبت سفارش | برای خودش، با وضعیت `pending` | برای هر کاربر |
| ویرایش و حذف سفارش | فقط سفارش `pending` خودش | همه |

وضعیت‌های سفارش: `pending` (در انتظار)، `paid` (پرداخت‌شده)، `shipped` (ارسال‌شده) و `cancelled` (لغوشده). کاربر عادی سفارش خود را فقط از طریق API می‌تواند لغو کند.

قیمت واحد هنگام ثبت از کتاب خوانده می‌شود و با تغییر بعدی قیمت کتاب عوض نمی‌شود.

## API

| متد | مسیر | کاربرد |
|---|---|---|
| POST | `/api/auth/register` | ثبت‌نام (`full_name`، `email`، `password` با حداقل ۸ کاراکتر) |
| POST | `/api/auth/token` | دریافت توکن (فرم `username` و `password`) |
| GET | `/api/auth/me` | کاربر فعلی |
| GET, POST | `/api/orders`، `/api/books`، `/api/users` | فهرست و ایجاد |
| GET, PUT, PATCH, DELETE | `/api/{orders,books,users}/{id}` | دیدن، جایگزینی، تغییر و حذف |
| GET | `/health` | بررسی سلامت |

فهرست‌ها پارامترهای `skip` و `limit` دارند (`limit` از ۱ تا ۱۰۰، پیش‌فرض ۵۰). مستندات کامل در `/docs` و `/redoc` است.

### نمونه‌ی درخواست

توکن ۸ ساعت اعتبار دارد:

```bash
curl -X POST http://localhost:8000/api/auth/token \
  -d "username=admin@jahad.ir&password=12345678"

TOKEN="مقدار access_token"

curl -X POST http://localhost:8000/api/orders \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -H "Idempotency-Key: order-001" \
  -d '{"book_id":1,"quantity":2}'

curl -X PATCH http://localhost:8000/api/orders/1 \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"status":"paid"}'
```

### Idempotency

`POST` به `/api/orders`، `/api/books` و `/api/users` هدر اختیاری `Idempotency-Key` را می‌پذیرد. تکرار درخواست با همان کلید و داده، پاسخ اول را برمی‌گرداند. همان کلید با داده‌ی متفاوت خطای 422 می‌دهد. کلیدها منقضی نمی‌شوند.

### کدهای وضعیت

| کد | معنی |
|---|---|
| 200 / 201 / 204 | موفق / ایجاد شد / حذف شد |
| 401 | وارد نشده‌اید یا توکن نامعتبر است |
| 403 | دسترسی ندارید یا توکن CSRF نامعتبر است |
| 404 | رکورد پیدا نشد (یا متعلق به شما نیست) |
| 409 | داده‌ی تکراری یا حذف رکوردِ در حال استفاده |
| 422 | ورودی یا شناسه‌ی نامعتبر |

## صفحه‌های وب

`/login`، `/register`، `/` (داشبورد)، `/web/books`، `/web/users` و `/web/orders`

## مهاجرت پایگاه داده

```bash
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe the change"
```

مهاجرت‌ها به ترتیب: جدول‌های اولیه، سال انتشار کتاب، احراز هویت و داده‌ی پیش‌فرض (ادمین و پنج کتاب).

## تست

```bash
pytest
```

تست‌ها روی SQLite درون‌حافظه‌ای اجرا می‌شوند و به سرور پایگاه داده نیاز ندارند.

## ساختار پروژه

```text
src/jahad/
  core/          تنظیمات، پایگاه داده و امنیت
  models/        مدل‌های SQLAlchemy
  schemas/       اعتبارسنجی ورودی و خروجی
  repositories/  کوئری‌ها
  services/      منطق برنامه
  routers/       API و صفحه‌های HTML
  templates/     قالب‌ها
  static/        فایل‌های CSS
migrations/      مهاجرت‌های Alembic
tests/
```
