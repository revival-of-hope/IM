from collections.abc import Generator
import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session
from app.core.settings import logger
from app.core.db import init_db, engine
from app.main import app
from app.repo.users import UserRepo
from app.services.uows import UOW
from app.services.users import UserService


@pytest.fixture(scope="function")
def client() -> Generator[TestClient]:
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="session")
def db() -> Generator[Session, None, None]:
    logger.info("[1] 开始初始化数据库")
    init_db()
    logger.info("[2] 数据库初始化完成")

    with Session(engine) as session:
        yield session

    SQLModel.metadata.drop_all(engine)


@pytest.fixture(scope="session")
def userrepo(db: Session) -> UserRepo:
    return UserRepo(db)


@pytest.fixture(scope="session")
def uow(db: Session) -> UOW:
    return UOW(db)


@pytest.fixture
def userservice(uow: UOW) -> UserService:
    return UserService(uow)
