class UserNotFound(Exception):
    def __init__(self, user_id: int) -> None:
        super().__init__(f"User {user_id} not found")


class FriendNotExist(Exception):
    def __init__(self, user_id: int, friend_id: int) -> None:
        super().__init__(f"User {user_id} and User {friend_id} are not friend")


class PasswordUnmatch(Exception):
    def __init__(self) -> None:
        super().__init__("Wrong Password")
