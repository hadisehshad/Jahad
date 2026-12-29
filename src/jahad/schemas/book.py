from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from jahad.schemas.common import Id, InputSchema, Name, PatchSchema, Price


class BookReplace(InputSchema):
    title: Name
    author: Name
    price: Price
    created_by: Id


class BookCreate(BookReplace):
    pass


class BookUpdate(PatchSchema):
    title: Name | None = None
    author: Name | None = None
    price: Price | None = None
    created_by: Id | None = None


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    price: Decimal
    created_by: int
