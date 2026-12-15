class UserNotFound(Exception):
    def __init__(self, user_id: int) -> None:
        super().__init__(f"User {user_id} not found")


class FriendNotExist(Exception):
    def __init__(self, user_id: int, friend_id: int) -> None:
        super().__init__(f"User {user_id} and User {friend_id} are not friend")


class PasswordUnmatch(Exception):
    def __init__(self) -> None:
        super().__init__("Wrong Password")


class UserAlreadyExists(Exception):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"User with email {email} already exists")


class FriendAlreadyExists(Exception):
    def __init__(self, user_id: int, friend_id: int) -> None:
        super().__init__(f"Friendship between {user_id} and {friend_id} already exists")


class CannotAddSelf(Exception):
    def __init__(self) -> None:
        super().__init__("Cannot add yourself as a friend")


class InvalidCredentials(Exception):
    def __init__(self) -> None:
        super().__init__("Invalid email or password")
