from datetime import datetime

from pydantic import BaseModel


class FriendShipDTO(BaseModel):
    friend_id: int
    name: str
    email: str
    status: str
    created_at: datetime


class UserCreateDTO(BaseModel):
    name: str
    email: str
    hashed_password: str


class FriendAddDTO(BaseModel):
    user_id: int
    friend_id: int
