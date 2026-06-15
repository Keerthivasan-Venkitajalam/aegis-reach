from sqlmodel import SQLModel, create_engine, Session
from contextlib import contextmanager
import os

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        url = os.getenv("DATABASE_URL", "sqlite:///./aegis_reach.db")
        _engine = create_engine(
            url,
            echo=False,
            connect_args={"check_same_thread": False},  # needed for SQLite + threads
        )
    return _engine


def reset_engine():
    """Dispose and nullify the engine — use in tests for DB isolation."""
    global _engine
    if _engine is not None:
        _engine.dispose()
        _engine = None


def init_db():
    SQLModel.metadata.create_all(get_engine())


@contextmanager
def get_session():
    with Session(get_engine()) as session:
        yield session
