from app.models.users import User
from app.repo.users import UserRepo


def create_default_user(
    userrepo: UserRepo,
    name: str = "Mike",
    email: str = "test@example.com",
    hashed_password: str = "test",
    is_admin: bool = False,
) -> User:
    user = userrepo.create_user(
        name=name,
        email=email,
        hashed_password=hashed_password,
        is_admin=is_admin,
    )
    return user


def test_get_users_list(userrepo: UserRepo) -> None:
    create_default_user(userrepo)
    users_list = userrepo.get_users_list()
    assert users_list is not None


def test_get_user_profile(userrepo: UserRepo) -> None:
    create_default_user(userrepo)
    profile = userrepo.get_user_profile()


def test_get_user_friends(userrepo: UserRepo) -> None:
    friends_list = userrepo.get_user_friends()


def test_create_user(userrepo: UserRepo) -> None:
    user = userrepo.create_user()


def test_add_friend(userrepo: UserRepo) -> None:
    friend = userrepo.add_friend()


def test_update_user_profile(userrepo: UserRepo) -> None:
    profile = userrepo.update_user_profile()


def test_delete_user(userrepo: UserRepo) -> None:
    userrepo.delete_user()


def test_delete_friend(userrepo: UserRepo) -> None:
    userrepo.delete_friend()
