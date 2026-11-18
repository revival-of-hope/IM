from sqlmodel import Session

from app.models.users import User


def test_user_default_values() -> None:
    user = User(name="Tom", email="test@example.com", hashed_password="test")

    assert user.is_admin is False
    assert user.created_at is not None
    assert user.created_at.tzinfo is not None


def test_user_creation(db: Session) -> None:
    user = User(name="Tom", email="test@example.com", hashed_password="test")
    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.name == "Tom"
    assert user.email == "tom@example.com"
    assert user.hashed_password == "test-hash"
