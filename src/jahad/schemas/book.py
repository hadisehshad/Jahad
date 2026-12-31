from decimal import Decimal

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from jahad.schemas.common import Id, InputSchema, Name, PatchSchema, Price

Year = Annotated[int, Field(gt=0, le=2100)]


class BookReplace(InputSchema):
    title: Name
    author: Name
    price: Price
    publication_year: Year
    created_by: Id


class BookCreate(BookReplace):
    created_by: Id | None = None


class BookUpdate(PatchSchema):
    title: Name | None = None
    author: Name | None = None
    price: Price | None = None
    publication_year: Year | None = None
    created_by: Id | None = None


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    price: Decimal
    publication_year: int | None
    created_by: int
