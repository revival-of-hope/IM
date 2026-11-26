import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.models.users import Friendship, User


def test_user_default_values() -> None:
    user = User(name="Tom", email="test@example.com", hashed_password="test")

    assert user.is_admin is False
    assert user.created_at is not None
    assert user.created_at.tzinfo is not None


def test_user_creation(db: Session) -> None:
    user = User(name="Tom", email="tom@example.com", hashed_password="test")

    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.name == "Tom"
    assert user.email == "tom@example.com"
    assert user.hashed_password == "test"


def test_friendship_creation(db: Session) -> None:
    user1 = User(name="Tom", email="tom@example.com", hashed_password="test")
    user2 = User(name="Jack", email="jack@example.com", hashed_password="test")

    db.add_all([user1, user2])
    db.flush()

    low_id, high_id = sorted((user1.id, user2.id))

    friendship = Friendship(
        user_low_id=low_id,
        user_high_id=high_id,
        requester_id=high_id,
    )

    db.add(friendship)
    db.commit()
    db.refresh(friendship)

    assert friendship.user_low_id == low_id
    assert friendship.user_high_id == high_id
    assert friendship.requester_id == high_id
    assert friendship.status == "pending"
    assert friendship.created_at is not None


@pytest.mark.parametrize(
    "low, high, requester, status",
    [
        (1, 0, 1, "pending"),  # 非法存储顺序
        (0, 0, 0, "pending"),  # 自我申请
        (0, 1, 2, "pending"),  # 非法申请人
        (0, 1, 0, "invalid"),  # 非法状态
    ],
    ids=[
        "invalid_order",
        "self_request",
        "invalid_requester",
        "invalid_status",
    ],
)
def test_friendship_constraints(
    db: Session,
    low: int,
    high: int,
    requester: int,
    status: str,
) -> None:
    users = [
        User(
            name=f"User{i}",
            email=f"user{i}@example.com",
            hashed_password="test",
        )
        for i in range(3)
    ]

    db.add_all(users)
    db.flush()

    ids = sorted(user.id for user in users)

    db.add(
        Friendship(
            user_low_id=ids[low],
            user_high_id=ids[high],
            requester_id=ids[requester],
            status=status,
        )
    )

    with pytest.raises(IntegrityError):
        db.flush()

    db.rollback()


def test_friendship_duplicate(db: Session) -> None:
    user1 = User(name="Tom", email="tom@example.com", hashed_password="test")
    user2 = User(name="Jack", email="jack@example.com", hashed_password="test")

    db.add_all([user1, user2])
    db.flush()

    low_id, high_id = sorted((user1.id, user2.id))

    db.add(
        Friendship(
            user_low_id=low_id,
            user_high_id=high_id,
            requester_id=low_id,
        )
    )
    db.flush()

    db.add(
        Friendship(
            user_low_id=low_id,
            user_high_id=high_id,
            requester_id=high_id,
        )
    )

    with pytest.raises(IntegrityError):
        db.flush()

    db.rollback()
