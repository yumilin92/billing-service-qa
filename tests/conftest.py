"""
Fixtures for the unit and API tests.

Every test gets its own empty in-memory database, so tests never share data and
never touch billing.db.
"""
import os

# Must be set before importing app.main, which creates tables on import;
# otherwise a stray billing.db appears on disk.
os.environ.setdefault("BILLING_DB_URL", "sqlite://")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def db_session():
    """Fresh in-memory SQLite database for one test.

    StaticPool keeps a single connection; otherwise in-memory SQLite gives each
    connection its own empty database and the tables would be missing.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session):
    """TestClient that uses the per-test database via dependency_overrides."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
