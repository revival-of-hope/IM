from sqlmodel import Session
from app.repo.users import UserRepo


class UOW:

    def __init__(self, session: Session) -> None:
        self.session = session
        self.users = UserRepo(session)

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

    def __enter__(self) -> UOW:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            self.rollback()
        finally:
            self.session.close()
