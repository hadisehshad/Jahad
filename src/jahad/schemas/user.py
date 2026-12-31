from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from jahad.schemas.common import InputSchema, Name, PatchSchema

Email = Annotated[str, StringConstraints(
    strip_whitespace=True, to_lower=True, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]


class UserReplace(InputSchema):
    full_name: Name
    email: Email


class UserCreate(UserReplace):
    pass


class UserUpdate(PatchSchema):
    full_name: Name | None = None
    email: Email | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str


class UserRegister(UserReplace):
    password: Annotated[str, StringConstraints(min_length=8, max_length=128)]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
