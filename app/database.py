"""SQLAlchemy setup. SQLite by default; tests swap in their own database."""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Read from the environment so tests and CI can point at a throwaway database.
SQLALCHEMY_DATABASE_URL = os.getenv("BILLING_DB_URL", "sqlite:///./billing.db")

# SQLite refuses cross-thread use by default, and FastAPI serves requests on
# several threads.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """One session per request, closed even if the request fails. Tests override this."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
