from pwdlib import PasswordHash

DUMMY_HASH = "$argon2id$v=19$m=65536,t=3,p=4$MjQyZWE1MzBjYjJlZTI0Yw$YTU4NGM5ZTZmYjE2NzZlZjY0ZWY3ZGRkY2U2OWFjNjk"
hash_method = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    return hash_method.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_method.verify(plain_password, hashed_password)
