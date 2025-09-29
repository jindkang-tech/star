"""Database configuration and SQLAlchemy session utilities.

This module creates the SQLite engine, a `SessionLocal` factory used by
request handlers, and the declarative `Base` class for ORM models.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# SQLite file placed at project root. `check_same_thread=False` allows using the
# same connection across different threads (FastAPI workers), which is safe when
# each request gets its own session.
DATABASE_URL = "sqlite:///./library.db"

# Engine used by the ORM and sessions
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Factory for per-request DB sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Declarative base class for ORM models."""
    pass
