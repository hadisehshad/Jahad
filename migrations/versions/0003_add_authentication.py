"""add password and role to users

Revision ID: 0003_auth
Revises: 0002_book_year
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_auth"
down_revision = "0002_book_year"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("password_hash", sa.String(200), nullable=True))
    op.add_column("users", sa.Column("role", sa.String(10), server_default="user", nullable=False))


def downgrade() -> None:
    op.drop_column("users", "role")
    op.drop_column("users", "password_hash")
