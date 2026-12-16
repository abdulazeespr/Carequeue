from dataclasses import dataclass
from enum import StrEnum


class Role(StrEnum):
    USER = "user"
    ADMIN = "admin"


@dataclass(frozen=True)
class User:
    id: int
    name: str
    phone: str
    role: Role
    password_hash: str | None = None
