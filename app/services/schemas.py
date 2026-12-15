from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserListSchema(BaseModel):
    data: list[UserSchema]


class UserSchema(BaseSchema):
    id: int
    name: str
    email: EmailStr
    created_at: datetime
    is_admin: bool


class FriendSchema(BaseSchema):
    friend_id: int
    requester_id: int
    name: str
    email: str
    status: str
    created_at: datetime


class FriendListSchema(BaseModel):
    data: list[FriendSchema]


class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayloadSchema(BaseModel):
    sub: str


class OAuthSchema(BaseModel):
    email: str
    password: str


class UserRegister(BaseModel):
    username: str
    email: str
    password: str
