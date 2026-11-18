from pydantic import EmailStr
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from sqlalchemy import CheckConstraint


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    __tablename__: str = "users"
    id: int = Field(default=None, primary_key=True)
    name: str = Field(
        min_length=1,
        max_length=50,
    )
    email: EmailStr | None = Field(default=None, max_length=255)
    hashed_password: str
    created_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )
    is_admin: bool = Field(default=False)


class Friendship(SQLModel, table=True):
    __tablename__: str = "friendships"
    __table_args__ = (
        CheckConstraint(
            "user_id != friend_id",
            name="ck_no_self_friendship",
        ),
        CheckConstraint(
            "status IN ('pending', 'accepted', 'rejected')",
            name="ck_friendship_status",
        ),
    )

    user_id: int = Field(
        foreign_key="users.id",
        primary_key=True,
    )
    friend_id: int = Field(
        foreign_key="users.id",
        primary_key=True,
    )
    status: str = Field(default="pending")


from typing import Literal

FriendshipStatus = Literal[
    "pending",
    "accepted",
    "rejected",
]
