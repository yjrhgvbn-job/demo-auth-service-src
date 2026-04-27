from dataclasses import dataclass


@dataclass(frozen=True)
class UserRecord:
    email: str
    password_hash: str


_USERS: list[UserRecord] = []


def add_user(email: str, password_hash: str) -> UserRecord:
    record = UserRecord(email=email, password_hash=password_hash)
    _USERS.append(record)
    return record


def list_users() -> list[UserRecord]:
    return list(_USERS)
