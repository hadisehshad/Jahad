"""add publication year to books

Revision ID: 0002_book_year
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_book_year"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Nullable, so books created before this migration stay valid.
    op.add_column("books", sa.Column("publication_year", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("books", "publication_year")
