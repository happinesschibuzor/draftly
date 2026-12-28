"""Database engine and session configuration."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""


database_url = make_url(settings.database_url)

if database_url.drivername == "postgresql":
    database_url = database_url.set(drivername="postgresql+psycopg")

connect_args = (
    {"check_same_thread": False} if database_url.drivername.startswith("sqlite") else {}
)

engine = create_engine(
    database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session]:
    """Provide a database session per request."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
