import pytest

from app.models.exceptions import FriendNotExist, UserNotFound
from app.repo.dto import FriendHandlerDTO
from app.services.users import UserService
from tests.utils.users import (
    seed_user,
    random_lower_string,
    random_email,
)


def test_user_register(userservice: UserService) -> None:
    username = random_lower_string()
    email = random_email()
    password = random_lower_string()

    result = userservice.user_register(
        username=username,
        email=email,
        password=password,
    )

    assert result.id is not None
    assert result.name == username
    assert result.email == email

    with userservice.uow as uow:
        user = uow.users.get_user_by_id(result.id)

        assert user is not None
        assert user.name == username
        assert user.email == email
        assert user.hashed_password
        assert user.hashed_password != password
        assert user.is_admin is False
        assert user.created_at is not None


def test_admin_get_users(userservice: UserService) -> None:
    users = [seed_user(userservice.uow) for _ in range(3)]

    result = userservice.admin_get_users(limit=10000)

    expected_ids = {user.id for user in users}
    actual_ids = {user.id for user in result.data}

    assert expected_ids.issubset(actual_ids)

    result = userservice.admin_get_users(offset=0, limit=2)

    assert len(result.data) == 2


def test_get_user_info(userservice: UserService) -> None:
    user = seed_user(userservice.uow)

    result = userservice.get_user_info(user.id)

    assert result.id == user.id
    assert result.name == user.name
    assert result.email == user.email


def test_get_user_info_not_found(userservice: UserService) -> None:
    with pytest.raises(UserNotFound):
        userservice.get_user_info(-1)


def test_add_friend(userservice: UserService) -> None:
    uow = userservice.uow

    user = seed_user(uow)
    friend = seed_user(uow)

    userservice.add_friend(user.id, friend.id)

    with uow:
        dto = FriendHandlerDTO(
            user_id=user.id,
            friend_id=friend.id,
        )
        friendship = uow.users.get_friend_pair(dto)

        assert friendship is not None
        assert friendship.user_low_id == min(user.id, friend.id)
        assert friendship.user_high_id == max(user.id, friend.id)
        assert friendship.requester_id == user.id
        assert friendship.status == "pending"
        assert friendship.created_at is not None


def test_get_friends(userservice: UserService) -> None:
    uow = userservice.uow

    user = seed_user(uow)
    friend = seed_user(uow)

    with uow:
        dto = FriendHandlerDTO(
            user_id=user.id,
            friend_id=friend.id,
        )

        uow.users.add_friend(dto)

        friendship = uow.users.get_friend_pair(dto)
        assert friendship is not None

        uow.users.accept_friend(friendship)
        assert friendship.status == "accepted"

        uow.commit()

    result = userservice.get_friends(user.id)
    reverse_result = userservice.get_friends(friend.id)

    assert len(result.data) == 1
    assert len(reverse_result.data) == 1


def test_get_friends_empty(userservice: UserService) -> None:
    user = seed_user(userservice.uow)

    result = userservice.get_friends(user.id)

    assert result.data == []


def test_delete_user(userservice: UserService) -> None:
    uow = userservice.uow
    user = seed_user(uow)

    userservice.delete_user(user.id)

    with uow:
        assert uow.users.get_user_by_id(user.id) is None


def test_delete_user_not_found(userservice: UserService) -> None:
    with pytest.raises(UserNotFound):
        userservice.delete_user(-1)


def test_delete_friend(userservice: UserService) -> None:
    uow = userservice.uow

    user = seed_user(uow)
    friend = seed_user(uow)

    dto = FriendHandlerDTO(
        user_id=user.id,
        friend_id=friend.id,
    )

    with uow:
        uow.users.add_friend(dto)
        uow.commit()

    userservice.delete_friend(user.id, friend.id)

    with uow:
        assert uow.users.get_friend_pair(dto) is None

        # 删除好友关系不应删除用户本身
        assert uow.users.get_user_by_id(user.id) is not None
        assert uow.users.get_user_by_id(friend.id) is not None


def test_delete_friend_not_exist(
    userservice: UserService,
) -> None:
    uow = userservice.uow

    user = seed_user(uow)
    friend = seed_user(uow)

    with pytest.raises(FriendNotExist):
        userservice.delete_friend(user.id, friend.id)
