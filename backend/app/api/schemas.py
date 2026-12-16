from pydantic import BaseModel, Field

from app.domain.entities import Role


class PatientLogin(BaseModel):
    name: str = Field(min_length=2, max_length=80, pattern=r"\S.*\S")
    phone: str = Field(max_length=20)


class AdminLogin(BaseModel):
    phone: str = Field(max_length=20)
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    name: str
    phone: str
    role: Role
