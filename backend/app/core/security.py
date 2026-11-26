from pwdlib import PasswordHash

hash_method = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    return hash_method.hash(plain_password)
