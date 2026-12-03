"""Alembic Migration Environment Configuration (PostgreSQL 16 + SQLAlchemy 2.x)။"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config.database import Base
from app.config.settings import settings

# Models အားလုံးကို Alembic autogenerate နှင့် metadata မှတ်မိစေရန် Import ပြုလုပ်ခြင်း
import app.models  # noqa: F401

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", settings.database_url)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Offline Mode ဖြင့် SQL Migration Scripts ထုတ်ပေးခြင်း။"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Online Mode ဖြင့် Database သို့ Migration တိုက်ရိုက်ပြုလုပ်ခြင်း။"""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
