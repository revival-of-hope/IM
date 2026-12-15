from datetime import datetime, UTC, timedelta
from typing import Any
from pwdlib import PasswordHash
import jwt
from app.core.config import settings

DUMMY_HASH = "$argon2id$v=19$m=65536,t=3,p=4$MjQyZWE1MzBjYjJlZTI0Yw$YTU4NGM5ZTZmYjE2NzZlZjY0ZWY3ZGRkY2U2OWFjNjk"
hash_method = PasswordHash.recommended()
ALGORITHM = "HS256"


def hash_password(plain_password: str) -> str:
    return hash_method.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_method.verify(plain_password, hashed_password)


def create_token(subject: str | Any, expires_delta: timedelta) -> str:
    expire_date = datetime.now(UTC) + expires_delta
    encode_content = {"exp": expire_date, "sub": str(subject)}
    encoded_jwt = jwt.encode(
        encode_content,
        settings.SECRET_KEY,
        algorithm=ALGORITHM,
    )
    return encoded_jwt
