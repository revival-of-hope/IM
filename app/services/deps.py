from collections.abc import Generator
from typing import Annotated
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import ValidationError
from sqlmodel import Session
import jwt

from app.core.config import settings
from app.core.security import ALGORITHM
from app.core.db import engine
from app.models.users import User
from app.services.schemas import TokenPayloadSchema
from app.services.uows import UOW
from app.services.users import UserService

OAuthDep = Annotated[OAuth2PasswordRequestForm, Depends()]

oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/access-token", scheme_name="Oauth2")

TokenDep = Annotated[str, Depends(oauth2)]


def get_db() -> Generator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]


def get_user_service(session: SessionDep) -> UserService:
    uow = UOW(session)
    return UserService(uow)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_current_user(session: SessionDep, token: TokenDep) -> User:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        sub = TokenPayloadSchema(**payload).sub

        user_id = int(sub)
    except (
        jwt.InvalidTokenError,
        ValueError,
        ValidationError,
    ) as e:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        ) from e

    user = session.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not authenticated",
        )

    return user


def get_current_user_id(user: Annotated[User, Depends(get_current_user)]) -> int | None:
    return user.id


CurrentUserID = Annotated[int, Depends(get_current_user_id)]


def get_admin_id(
    user: Annotated[User, Depends(get_current_user)],
) -> int | None:
    if not user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Insufficient permissions",
        )

    return user.id


AdminID = Annotated[int, Depends(get_admin_id)]
