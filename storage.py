from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class UserRecord:
    email: str
    password_hash: str


_USERS: list[UserRecord] = []


def get_user(email: str) -> Optional[UserRecord]:
    for record in _USERS:
        if record.email == email:
            return record
    return None


def add_user(email: str, password_hash: str) -> UserRecord:
    if get_user(email) is not None:
        raise ValueError(f"user already exists: {email}")

    record = UserRecord(email=email, password_hash=password_hash)
    _USERS.append(record)
    return record


def list_users() -> list[UserRecord]:
    return list(_USERS)


def clear_users() -> None:
    _USERS.clear()
