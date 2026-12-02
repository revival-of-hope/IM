from collections.abc import Generator
from typing import Annotated
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from app.core.db import engine
from app.services.uows import UOW
from app.services.users import UserService

OAuthDep=Annotated[OAuth2PasswordRequestForm,Depends()]


def get_db() -> Generator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]


def get_user_service(session: SessionDep) -> UserService:
    uow = UOW(session)
    return UserService(uow)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]

def 