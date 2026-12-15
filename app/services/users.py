from app.core.security import DUMMY_HASH, hash_password, verify_password
from app.models.exceptions import (
    CannotAddSelf,
    FriendAlreadyExists,
    FriendNotExist,
    InvalidCredentials,
    UserAlreadyExists,
    UserNotFound,
)
from app.repo.dto import FriendHandlerDTO, UserCreateDTO, UserListDTO
from app.services.schemas import (
    FriendListSchema,
    FriendSchema,
    OAuthSchema,
    UserListSchema,
    UserSchema,
)
from app.services.uows import UOW


class UserService:
    def __init__(self, uow: UOW) -> None:
        self.uow = uow

    def admin_get_users(self, offset: int = 0, limit: int = 100) -> UserListSchema:
        with self.uow as uow:
            dto = UserListDTO(offset=offset, limit=limit)
            users = uow.users.get_users_list(dto)

            return UserListSchema(
                data=[UserSchema.model_validate(user) for user in users]
            )

    def get_user_info(self, user_id: int) -> UserSchema:
        with self.uow as uow:
            user = uow.users.get_user_by_id(user_id)
            if user is None:
                raise UserNotFound(user_id)

            return UserSchema.model_validate(user)

    def get_friends(self, user_id: int) -> FriendListSchema:
        with self.uow as uow:
            lists = uow.users.get_user_friends(user_id)
            return FriendListSchema(
                data=[FriendSchema.model_validate(friend) for friend in lists]
            )

    def user_register(self, username: str, email: str, password: str) -> UserSchema:
        with self.uow as uow:
            user = uow.users.get_user_by_email(email)

            if user is not None:
                raise UserAlreadyExists(email)

            dto = UserCreateDTO(
                name=username,
                email=email,
                hashed_password=hash_password(password),
            )
            user = uow.users.create_user(dto)
            uow.commit()

            return UserSchema.model_validate(user)

    def add_friend(self, user_id: int, friend_id: int) -> None:
        if user_id == friend_id:
            raise CannotAddSelf()

        with self.uow as uow:
            if uow.users.get_user_by_id(user_id) is None:
                raise UserNotFound(user_id)

            if uow.users.get_user_by_id(friend_id) is None:
                raise UserNotFound(friend_id)

            dto = FriendHandlerDTO(
                user_id=user_id,
                friend_id=friend_id,
            )

            if uow.users.get_friend_pair(dto) is not None:
                raise FriendAlreadyExists(user_id, friend_id)

            uow.users.add_friend(dto)
            uow.commit()

    def delete_user(self, user_id: int) -> None:
        with self.uow as uow:
            user = uow.users.get_user_by_id(user_id)

            if user is None:
                raise UserNotFound(user_id)

            uow.users.delete_user(user)
            uow.commit()

    def delete_friend(self, user_id: int, friend_id: int) -> None:
        with self.uow as uow:
            dto = FriendHandlerDTO(user_id=user_id, friend_id=friend_id)
            friend = uow.users.get_friend_pair(dto)

            if friend is None:
                raise FriendNotExist(user_id, friend_id)

            uow.users.delete_friend(friend)
            uow.commit()

    def verify_user(self, form: OAuthSchema) -> int:
        with self.uow as uow:
            user = uow.users.get_user_by_email(form.email)

            if user is None:
                verify_password(form.password, DUMMY_HASH)
                raise InvalidCredentials()

            if not verify_password(form.password, user.hashed_password):
                raise InvalidCredentials()

            return user.id
