from sqlmodel import Session

from app.models.users import Friendship, User


def test_user_default_values() -> None:
    user = User(name="Tom", email="test@example.com", hashed_password="test")

    assert user.is_admin is False
    assert user.created_at is not None
    assert user.created_at.tzinfo is not None


def test_user_creation(db: Session) -> None:
    user = User(name="test", email="tom@example.com", hashed_password="test")
    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.name == "test"
    assert user.email == "tom@example.com"
    assert user.hashed_password == "test"


def test_friendship_creation(db: Session) -> None:
    user1 = User(name="Tom", email="tom@example.com", hashed_password="test")
    user2 = User(name="Jack", email="jack@example.com", hashed_password="test")

    db.add(user1)
    db.add(user2)
    db.commit()
    db.refresh(user1)
    db.refresh(user2)

    friendship = Friendship(
        user_id=user1.id,
        friend_id=user2.id,
    )
    db.add(friendship)
    db.commit()

    assert friendship.status == "pending"
