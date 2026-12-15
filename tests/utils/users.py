from app.core.security import hash_password
from app.models.users import User
from app.repo.dto import UserCreateDTO
from app.repo.users import UserRepo
from app.services.uows import UOW
from tests.utils.utils import random_email, random_lower_string


def create_random_user(userrepo: UserRepo) -> User:
    name = random_lower_string()
    email = random_email()
    password = random_lower_string()
    userdto = UserCreateDTO(
        name=name,
        email=email,
        hashed_password=hash_password(password),
    )
    return userrepo.create_user(userdto)


def seed_user(uow: UOW) -> User:
    with uow:
        user = create_random_user(uow.users)
        uow.session.flush()
        uow.commit()

        return user
