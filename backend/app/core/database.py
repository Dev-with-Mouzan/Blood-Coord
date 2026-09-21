# SQLAlchemy engine/session with retry logic

import time
import logging
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError, DBAPIError, InterfaceError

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

MAX_RETRIES = 3
RETRY_DELAY = 0.5


def get_db():
    """Database session dependency with retry on transient connection failures."""
    for attempt in range(MAX_RETRIES):
        db = SessionLocal()
        try:
            yield db
            return
        except (OperationalError, DBAPIError, InterfaceError) as e:
            db.close()
            if attempt < MAX_RETRIES - 1:
                delay = RETRY_DELAY * (2 ** attempt)
                logger.warning(
                    "DB connection error (attempt %d/%d), retrying in %.1fs: %s",
                    attempt + 1, MAX_RETRIES, delay, e,
                )
                time.sleep(delay)
            else:
                raise
        finally:
            try:
                db.close()
            except Exception:
                pass
