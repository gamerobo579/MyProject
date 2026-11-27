"""Engine / session factory. SQLite for local development, PostgreSQL in production (DATABASE_URL)."""
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    pass


_url = get_settings().database_url
if _url.startswith("postgresql://"):          # use the psycopg 3 driver
    _url = _url.replace("postgresql://", "postgresql+psycopg://", 1)
_sqlite = _url.startswith("sqlite")

engine = create_engine(_url, pool_pre_ping=True, connect_args={"check_same_thread": False, "timeout": 30} if _sqlite else {})

if _sqlite:
    @event.listens_for(engine, "connect")
    def _pragmas(dbapi_conn, _):               # WAL lets the API read while a sync writes
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA synchronous=NORMAL")
        cur.close()

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)


def init_db() -> None:
    from app import models  # noqa: F401  (register tables)
    Base.metadata.create_all(engine)


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db


@contextmanager
def session_scope() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db
