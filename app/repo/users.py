from sqlmodel import and_, or_, select, desc

from app.models.datas import FriendshipStatus
from app.models.users import Friendship, User
from app.repo.base import BaseRepo
from app.repo.dto import FriendHandlerDTO, FriendShipDTO, UserCreateDTO, UserListDTO


class UserRepo(BaseRepo):

    def get_users_list(self, dto: UserListDTO) -> list[User]:
        statement = (
            select(User)
            .order_by(
                desc(User.created_at),
                desc(User.id),
            )
            .offset(dto.offset)
            .limit(dto.limit)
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
                        Friendship.user_low_id == user_id,
                        User.id == Friendship.user_high_id,
                    ),
                    and_(
                        Friendship.user_high_id == user_id,
                        User.id == Friendship.user_low_id,
                    ),
                ),
            )
            .where(
                or_(
                    (Friendship.status == FriendshipStatus.ACCEPTED),
                    (Friendship.status == FriendshipStatus.PENDING),
                ),
            )
            .order_by(desc(Friendship.created_at))
        )

        rows = self._session.exec(statement).all()
        return [
            FriendShipDTO(
                friend_id=friend_id,
                name=name,
                email=email,
                requester_id=friendship.requester_id,
                status=friendship.status,
                created_at=friendship.created_at,
            )
            for friendship, friend_id, name, email in rows
        ]

    def get_friend_pair(self, frienddto: FriendHandlerDTO) -> Friendship | None:
        low_id, high_id = sorted((frienddto.user_id, frienddto.friend_id))
        friendship = self._session.get(
            Friendship,
            (low_id, high_id),
        )
        return friendship

    def create_user(self, userdto: UserCreateDTO) -> User:
        user = User(
            name=userdto.name,
            email=userdto.email,
            hashed_password=userdto.hashed_password,
        )
        self._session.add(user)
        self._session.flush()
        return user

    def add_friend(self, frienddto: FriendHandlerDTO) -> None:
        low_id, high_id = sorted((frienddto.user_id, frienddto.friend_id))

        friendship = Friendship(
            user_low_id=low_id,
            user_high_id=high_id,
            requester_id=frienddto.user_id,
            status=FriendshipStatus.PENDING,
        )

        self._session.add(friendship)
        self._session.flush()

    def accept_friend(self, friend: Friendship) -> None:
        friend.status = FriendshipStatus.ACCEPTED
        self._session.add(friend)
        self._session.flush()

    def delete_user(self, user: User) -> None:
        self._session.delete(user)
        self._session.flush()

    def delete_friend(self, friend: Friendship) -> None:
        self._session.delete(friend)
        self._session.flush()
