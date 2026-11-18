from collections.abc import Generator
import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session

from app.core.db import init_db, engine
from app.main import app


@pytest.fixture(scope="function")
def client() -> Generator[TestClient]:
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="session")
def db() -> Generator[Session]:
    with Session(engine) as session:
        init_db()
        yield session
        SQLModel.metadata.drop_all(engine)
