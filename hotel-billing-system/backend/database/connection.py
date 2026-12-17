"""SQLite connection. Set BILLING_DB to use a different database file."""
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "billing.db"


def create_session_factory(path=None):
    path = path or os.getenv("BILLING_DB") or DEFAULT_PATH
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
