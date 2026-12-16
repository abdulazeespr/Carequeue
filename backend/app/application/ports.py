from typing import Protocol

from app.domain.entities import Role, User


class UserRepository(Protocol):
    async def get(self, user_id: int) -> User | None: ...

    async def get_by_phone(self, phone: str) -> User | None: ...

    async def add(self, name: str, phone: str, role: Role, password_hash: str | None = None) -> User:
        """Save a new user. Raises PhoneTaken if the phone is already registered."""
        ...


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password_hash: str, password: str) -> bool: ...
