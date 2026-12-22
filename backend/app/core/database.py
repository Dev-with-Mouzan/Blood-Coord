# SQLAlchemy engine/session with retry logic

import logging
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import inspect, text

from app.core.config import settings

logger = logging.getLogger(__name__)

# check_same_thread only needed for sqlite; harmless to set conditionally
connect_args = (
    {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

# Remote Postgres providers (e.g. Neon) close idle SSL connections server-side,
# which surfaces as "SSL connection has been closed unexpectedly" when a stale
# pooled connection is reused. pool_pre_ping validates each checkout and
# transparently reconnects; pool_recycle bounds connection age as a backstop.
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=280,
    pool_size=5,
    max_overflow=5,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Provide a SQLAlchemy session and always release it cleanly."""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def ensure_email_auth_schema() -> None:
    """Migrate legacy SQLite phone auth columns before app startup queries run."""
    if engine.dialect.name != "sqlite":
        return

    inspector = inspect(engine)
    table_columns = {
        table: {column["name"] for column in inspector.get_columns(table)}
        for table in ("donors", "requesters", "verification_codes")
        if inspector.has_table(table)
    }

    renames = (
        ("donors", "phone_number", "email"),
        ("donors", "phone_verified", "email_verified"),
        ("requesters", "phone_number", "email"),
        ("requesters", "phone_verified", "email_verified"),
        ("verification_codes", "phone_number", "email"),
    )

    with engine.begin() as connection:
        for table, old_name, new_name in renames:
            columns = table_columns.get(table, set())
            if old_name in columns and new_name not in columns:
                connection.execute(text(
                    f'ALTER TABLE "{table}" RENAME COLUMN "{old_name}" TO "{new_name}"'
                ))
