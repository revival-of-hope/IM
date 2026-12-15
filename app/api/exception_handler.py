from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.models.exceptions import (
    UserNotFound,
    UserAlreadyExists,
    FriendNotExist,
    FriendAlreadyExists,
    CannotAddSelf,
    InvalidCredentials,
)

EXCEPTION_MAP: dict[type[Exception], tuple[int, str]] = {
    UserNotFound: (404, "User not found"),
    UserAlreadyExists: (409, "Email already registered"),
    FriendNotExist: (404, "Friend not found"),
    FriendAlreadyExists: (409, "Friend already exists"),
    CannotAddSelf: (400, "Cannot add yourself as a friend"),
    InvalidCredentials: (401, "Invalid email or password"),
}


async def business_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    status_code, detail = EXCEPTION_MAP[type(exc)]

    return JSONResponse(
        status_code=status_code,
        content={"detail": detail},
    )


def register_exception_handlers(app: FastAPI) -> None:
    for exc_type in EXCEPTION_MAP:
        app.add_exception_handler(
            exc_type,
            business_exception_handler,
        )
