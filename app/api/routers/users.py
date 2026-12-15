from typing import Annotated
from fastapi import APIRouter, Query
from app.services.deps import AdminID, CurrentUserID, UserServiceDep
from app.services.schemas import (
    FriendListSchema,
    UserListSchema,
    UserRegister,
    UserSchema,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", status_code=200)
def admin_get_users(
    _: AdminID,
    service: UserServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 20,
) -> UserListSchema:
    return service.admin_get_users(
        offset=offset,
        limit=limit,
    )


@router.get("/me", status_code=200)
def get_user_info(
    id: CurrentUserID,
    service: UserServiceDep,
) -> UserSchema:
    return service.get_user_info(id)


@router.get("/me/friends", status_code=200)
def get_friends(
    id: CurrentUserID,
    service: UserServiceDep,
) -> FriendListSchema:
    friendlist = service.get_friends(id)
    return friendlist


@router.post("", status_code=201)
def user_register(service: UserServiceDep, user_in: UserRegister) -> UserSchema:
    return service.user_register(
        user_in.username,
        user_in.email,
        user_in.password,
    )


@router.post("/me/friends", status_code=204)
def add_friend(
    id: CurrentUserID,
    service: UserServiceDep,
    friend_id: int,
) -> None:
    service.add_friend(id, friend_id)


@router.delete("/me", status_code=204)
def delete_user(
    id: CurrentUserID,
    service: UserServiceDep,
) -> None:
    service.delete_user(id)


@router.delete("/me/friends/{friend_id}", status_code=204)
def delete_friend(
    id: CurrentUserID,
    service: UserServiceDep,
    friend_id: int,
) -> None:
    service.delete_friend(id, friend_id)
