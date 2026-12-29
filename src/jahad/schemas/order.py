from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from jahad.models.order import OrderStatus
from jahad.schemas.common import Id, InputSchema, PatchSchema, Price

Quantity = Annotated[int, Field(gt=0, le=100_000)]


class OrderReplace(InputSchema):
    user_id: Id
    book_id: Id
    quantity: Quantity
    unit_price: Price
    status: OrderStatus


class OrderCreate(OrderReplace):
    status: OrderStatus = OrderStatus.PENDING


class OrderUpdate(PatchSchema):
    user_id: Id | None = None
    book_id: Id | None = None
    quantity: Quantity | None = None
    unit_price: Price | None = None
    status: OrderStatus | None = None


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    quantity: int
    unit_price: Decimal
    status: OrderStatus
    created_at: datetime
    updated_at: datetime
