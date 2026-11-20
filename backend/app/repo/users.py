from sqlmodel import and_, or_, select, desc

from app.models.datas import FriendshipStatus
from app.models.users import Friendship, User
from app.repo.base import BaseRepo
from app.repo.dto import FriendAddDTO, FriendShipDTO, UserCreateDTO


class UserRepo(BaseRepo):
    def get_users_list(self, offset: int, limit: int) -> list[User]:
        statement = (
            select(User)
            .order_by(
                desc(User.created_at),
                desc(User.id),
            )
            .offset(offset)
            .limit(limit)
        )
        users = self._session.exec(statement).all()
        return list(users)

    def get_user_by_id(self, user_id: int) -> User | None:
        user = self._session.get(User, user_id)
        return user

    def get_user_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        user = self._session.exec(statement).first()
        return user

    def get_user_friends(self, user_id: int) -> list[FriendShipDTO]:
        statement = (
            select(Friendship, User.id, User.name, User.email)
            .join(
                User,
                or_(
                    and_(
                        Friendship.user_id == user_id,
                        User.id == Friendship.friend_id,
                    ),
                    and_(
                        Friendship.friend_id == user_id,
                        User.id == Friendship.user_id,
                    ),
                ),
            )
            .where(Friendship.status==FriendshipStatus.ACCEPTED)
            .order_by(desc(Friendship.created_at))
        )

        rows = self._session.exec(statement).all()
        return [
            FriendShipDTO(
                friend_id=friend_id,
                name=name,
                email=email,
                status=friendship.status,
                created_at=friendship.created_at,
            )
            for friendship, friend_id, name, email in rows
        ]

    def create_user(self, userdto: UserCreateDTO) -> User:
        user = User(
            name=userdto.name,
            email=userdto.email,
            hashed_password=userdto.hashed_password,
        )
        self._session.add(user)
        self._session.flush()
        return user

    def add_friend(self,frienddto:FriendAddDTO)->None:
        friendship=

    def update_user_profile(self): ...
    def delete_user(self): ...
    def delete_friend(self): ...
