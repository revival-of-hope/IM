from app.core.settings import settings
from sqlmodel import create_engine

engine = create_engine(
    str(settings.DSN),
    connect_args={
        "connect_timeout": 5,
    },
)


def init_db() -> None:

    import app.models.users
    from sqlmodel import SQLModel

    SQLModel.metadata.create_all(engine)
