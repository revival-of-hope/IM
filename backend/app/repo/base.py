from abc import ABC
from sqlmodel import Session


class BaseRepo(ABC):
    def __init__(self, session: Session) -> None:
        self._session = session
