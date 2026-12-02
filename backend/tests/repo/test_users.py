from app.models.datas import FriendshipStatus
from app.repo.dto import FriendHandlerDTO, UserListDTO
from app.repo.users import UserRepo
from tests.utils.users import create_random_user


def test_create_user(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)

    assert user.id is not None
    assert userrepo.get_user_by_id(user.id) is not None


def test_get_users_list(userrepo: UserRepo) -> None:
    user1 = create_random_user(userrepo)
    user2 = create_random_user(userrepo)
    dto = UserListDTO(offset=0, limit=2)
    users_list = userrepo.get_users_list(dto)
    user_ids = [user.id for user in users_list]

    expected = sorted(
        [user1, user2],
        key=lambda user: (user.created_at, user.id),
        reverse=True,
    )

    assert user_ids == [user.id for user in expected]


def test_get_users_list_pagination(userrepo: UserRepo) -> None:
    for _ in range(4):
        create_random_user(userrepo)

    users = userrepo.get_users_list(UserListDTO(offset=0, limit=4))

    page1 = userrepo.get_users_list(UserListDTO(offset=0, limit=2))
    page2 = userrepo.get_users_list(UserListDTO(offset=2, limit=2))

    assert len(users) == 4
    assert len(page1) == 2
    assert len(page2) == 2

    assert [user.id for user in page1 + page2] == [user.id for user in users]

    assert {user.id for user in page1}.isdisjoint({user.id for user in page2})


def test_get_user_profile(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)

    profile_by_id = userrepo.get_user_by_id(user.id)
    profile_by_email = userrepo.get_user_by_email(user.email)

    assert profile_by_id is not None
    assert profile_by_id.id == user.id

    assert profile_by_email is not None
    assert profile_by_email.id == user.id


def test_get_user_friends(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)

    assert userrepo.get_user_friends(user.id) == []


def test_add_friend(userrepo: UserRepo) -> None:
    user1 = create_random_user(userrepo)
    user2 = create_random_user(userrepo)

    friend, user = sorted(
        [user1, user2],
        key=lambda user: user.id,
    )

    frienddto = FriendHandlerDTO(
        user_id=user.id,
        friend_id=friend.id,
    )

    userrepo.add_friend(frienddto)

    friendship = userrepo.get_friend_pair(frienddto)

    assert friendship is not None
    assert friendship.user_low_id == friend.id
    assert friendship.user_high_id == user.id
    assert friendship.requester_id == user.id
    assert friendship.status == FriendshipStatus.PENDING


def test_get_friend_pair(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)
    friend = create_random_user(userrepo)

    forward = FriendHandlerDTO(
        user_id=user.id,
        friend_id=friend.id,
    )

    reverse = FriendHandlerDTO(
        user_id=friend.id,
        friend_id=user.id,
    )

    assert userrepo.get_friend_pair(forward) is None

    userrepo.add_friend(forward)

    friendship1 = userrepo.get_friend_pair(forward)
    friendship2 = userrepo.get_friend_pair(reverse)

    assert friendship1 is not None
    assert friendship2 is not None

    assert friendship1.user_low_id == friendship2.user_low_id
    assert friendship1.user_high_id == friendship2.user_high_id
    assert friendship1.requester_id == friendship2.requester_id


def test_get_user_friends_with_friendship(
    userrepo: UserRepo,
) -> None:
    user = create_random_user(userrepo)
    friend = create_random_user(userrepo)
    unrelated_user = create_random_user(userrepo)

    frienddto = FriendHandlerDTO(
        user_id=user.id,
        friend_id=friend.id,
    )

    userrepo.add_friend(frienddto)

    user_friends = userrepo.get_user_friends(user.id)
    friend_friends = userrepo.get_user_friends(friend.id)

    assert len(user_friends) == 1
    assert len(friend_friends) == 1

    assert user_friends[0].friend_id == friend.id
    assert user_friends[0].name == friend.name
    assert user_friends[0].email == friend.email
    assert user_friends[0].requester_id == user.id
    assert user_friends[0].status == FriendshipStatus.PENDING

    assert friend_friends[0].friend_id == user.id
    assert friend_friends[0].requester_id == user.id
    assert friend_friends[0].status == FriendshipStatus.PENDING

    assert userrepo.get_user_friends(unrelated_user.id) == []


def test_accept_friend(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)
    friend = create_random_user(userrepo)

    frienddto = FriendHandlerDTO(
        user_id=user.id,
        friend_id=friend.id,
    )

    userrepo.add_friend(frienddto)

    friendship = userrepo.get_friend_pair(frienddto)

    assert friendship is not None
    assert friendship.status == FriendshipStatus.PENDING

    userrepo.accept_friend(friendship)

    friendship = userrepo.get_friend_pair(frienddto)

    assert friendship is not None
    assert friendship.status == FriendshipStatus.ACCEPTED
    assert friendship.requester_id == user.id

    user_friends = userrepo.get_user_friends(user.id)
    friend_friends = userrepo.get_user_friends(friend.id)

    assert len(user_friends) == 1
    assert len(friend_friends) == 1

    assert user_friends[0].status == FriendshipStatus.ACCEPTED
    assert friend_friends[0].status == FriendshipStatus.ACCEPTED


def test_delete_user(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)

    user_id = user.id
    email = user.email

    userrepo.delete_user(user)

    assert userrepo.get_user_by_id(user_id) is None
    assert userrepo.get_user_by_email(email) is None


def test_delete_friend(userrepo: UserRepo) -> None:
    user = create_random_user(userrepo)
    friend = create_random_user(userrepo)

    forward = FriendHandlerDTO(
        user_id=user.id,
        friend_id=friend.id,
    )

    reverse = FriendHandlerDTO(
        user_id=friend.id,
        friend_id=user.id,
    )

    userrepo.add_friend(forward)

    friendship = userrepo.get_friend_pair(forward)

    assert friendship is not None

    userrepo.delete_friend(friendship)

    assert userrepo.get_friend_pair(forward) is None
    assert userrepo.get_friend_pair(reverse) is None

    assert userrepo.get_user_friends(user.id) == []
    assert userrepo.get_user_friends(friend.id) == []
