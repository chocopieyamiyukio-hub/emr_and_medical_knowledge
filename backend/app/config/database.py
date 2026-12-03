"""PostgreSQL / SQLAlchemy 2.x Database ချိတ်ဆက်မှုနှင့် Dialect-compatible Type များ။"""

from collections.abc import Generator
from typing import Any
from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, BigInteger, Integer, Text, create_engine, event, text
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.types import CHAR, TypeDecorator

from app.config.settings import settings


class GUID(TypeDecorator[UUID]):
    """PostgreSQL UUID နှင့် SQLite CHAR(36) နှစ်မျိုးလုံးတွင် ကိုက်ညီစွာ အလုပ်လုပ်သော UUID Type။"""

    impl = CHAR(36)
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value if isinstance(value, UUID) else UUID(str(value))
        return str(value)

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        return value if isinstance(value, UUID) else UUID(str(value))


# PostgreSQL နှင့် SQLite စမ်းသပ်မှုများတွင် အသုံးပြုရန် Dialect-safe Types
JSONBType = JSONB().with_variant(JSON(), "sqlite")
TSVectorType = TSVECTOR().with_variant(Text(), "sqlite")
EmbeddingVectorType = Vector(384).with_variant(JSON(), "sqlite")
BigIntPKType = BigInteger().with_variant(Integer(), "sqlite")


def build_engine(database_url: str) -> Engine:
    """Database URL ပေါ်မူတည်၍ SQLAlchemy Engine တည်ဆောက်ခြင်း။"""
    if database_url.startswith("sqlite"):
        engine_instance = create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )

        @event.listens_for(engine_instance, "connect")
        def _set_sqlite_pragma(dbapi_connection: Any, _connection_record: Any) -> None:
            # SQLite တွင် Foreign key integrity ကို မဖြစ်မနေ ဖွင့်ထားခြင်း
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine_instance

    return create_engine(database_url, pool_pre_ping=True)


engine = build_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """ORM Model အားလုံး၏ အခြေခံ Declarative Base Class။"""



def ensure_postgres_extensions(target_engine: Engine) -> None:
    """PostgreSQL ပေါ်တွင် pgvector နှင့် pg_trgm extensions များ ဖွင့်လှစ်ခြင်း။"""
    if target_engine.dialect.name != "postgresql":
        return
    with target_engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))


def get_db() -> Generator[Session, None, None]:
    """FastAPI Request တစ်ခုစီအတွက် Database Session ထုတ်ပေးသည့် Dependency။"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
