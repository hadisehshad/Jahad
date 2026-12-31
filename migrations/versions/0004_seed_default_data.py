"""add the default admin and books

Revision ID: 0004_seed
Revises: 0003_auth
"""
from decimal import Decimal

from alembic import op
import sqlalchemy as sa

from jahad.core.security import hash_password

revision = "0004_seed"
down_revision = "0003_auth"
branch_labels = None
depends_on = None

ADMIN_EMAIL = "admin@jahad.ir"
ADMIN_PASSWORD = "12345678"  # for local development; change it before deploying

BOOKS = [
    ("Refactoring", "کنت بک، مارتین فاولر", 1999, "52.79"),
    ("Design Patterns", "اریک گاما، ریچارد هلم، رالف جانسون، جان ولیسیدز", 1994, "52.79"),
    ("Code Complete", "استیو مک‌کانل", 1993, "47.99"),
    ("Clean Code", "رابرت سیسیل مارتین", 2008, "47.99"),
    ("The Pragmatic Programmer", "اندی هانت، دیو توماس", 1999, "43.99"),
]

users = sa.table(
    "users", sa.column("id", sa.Integer), sa.column("full_name", sa.String),
    sa.column("email", sa.String), sa.column("password_hash", sa.String), sa.column("role", sa.String),
)
books = sa.table(
    "books", sa.column("id", sa.Integer), sa.column("title", sa.String), sa.column("author", sa.String),
    sa.column("publication_year", sa.Integer), sa.column("price", sa.Numeric),
    sa.column("created_by", sa.Integer),
)


def upgrade() -> None:
    connection = op.get_bind()
    find_admin = sa.select(users.c.id).where(users.c.email == ADMIN_EMAIL)
    admin_id = connection.scalar(find_admin)
    if admin_id is None:
        connection.execute(users.insert().values(
            full_name="ادمین", email=ADMIN_EMAIL,
            password_hash=hash_password(ADMIN_PASSWORD), role="admin",
        ))
        admin_id = connection.scalar(find_admin)

    for title, author, year, price in BOOKS:
        exists = sa.select(books.c.id).where(books.c.title == title, books.c.author == author)
        if connection.scalar(exists) is None:
            connection.execute(books.insert().values(
                title=title, author=author, publication_year=year,
                price=Decimal(price), created_by=admin_id,
            ))


def downgrade() -> None:
    # The seeded rows may be used by orders, so they are kept.
    pass
