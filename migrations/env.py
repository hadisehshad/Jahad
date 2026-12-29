from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from jahad.core.config import get_settings
from jahad.core.database import Base
from jahad.models import book, idempotency, order, user  # noqa: F401

fileConfig(context.config.config_file_name)

if context.is_offline_mode():
    context.configure(url=get_settings().database_url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    with create_engine(get_settings().database_url).connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
