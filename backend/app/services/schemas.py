from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserListSchema(BaseModel):
    data: list[UserSchema]


class UserSchema(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime
    is_admin: bool


class FriendSchema(BaseModel):
    friend_id: int
    requester_id: int
    name: str
    email: str
    status: str
    created_at: datetime


class FriendListSchema(BaseModel):
    data: list[FriendSchema]
