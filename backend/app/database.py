"""
SQLAlchemy database connection setup.
Supports MySQL (recommended for production) via PyMySQL, with graceful fallback
to SQLite for seamless local academic demos when MySQL is unavailable.
"""

import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import BACKEND_DIR, settings

logger = logging.getLogger(__name__)

Base = declarative_base()

_sqlite_fallback_url = f"sqlite:///{(BACKEND_DIR / 'construction_ai.db').as_posix()}"


def _build_engine():
    target_url = settings.DATABASE_URL
    is_sqlite = target_url.startswith("sqlite")

    try:
        connect_args = {"check_same_thread": False} if is_sqlite else {}
        eng = create_engine(
            target_url,
            connect_args=connect_args,
            pool_pre_ping=True,
            future=True,
        )
        # Verify connectivity early
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_type = "SQLite" if is_sqlite else "MySQL"
        logger.info("Connected to %s database successfully.", db_type)
        return eng, db_type
    except Exception as exc:
        if not is_sqlite and settings.DB_ALLOW_SQLITE_FALLBACK:
            logger.warning(
                "Could not connect to MySQL (%s). Falling back to SQLite demo database.",
                exc,
            )
            eng = create_engine(
                _sqlite_fallback_url,
                connect_args={"check_same_thread": False},
                pool_pre_ping=True,
                future=True,
            )
            return eng, "SQLite (Fallback)"
        raise


engine, ACTIVE_DB_ENGINE = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def get_db():
    """FastAPI dependency yielding a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all ORM tables if they do not yet exist."""
    from app.models import entities  # noqa: F401 - ensures models register on Base
    Base.metadata.create_all(bind=engine)
