from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from jahad.models.order import OrderStatus

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
Quantity = Annotated[int, Field(gt=0, le=100_000)]
Price = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]


class OrderReplace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_name: Name
    product_name: Name
    quantity: Quantity
    unit_price: Price
    status: OrderStatus


class OrderCreate(OrderReplace):
    status: OrderStatus = OrderStatus.PENDING


class OrderUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_name: Name | None = None
    product_name: Name | None = None
    quantity: Quantity | None = None
    unit_price: Price | None = None
    status: OrderStatus | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_nulls(cls, data: Any) -> Any:
        if isinstance(data, dict) and any(value is None for value in data.values()):
            raise ValueError("Fields cannot be null")
        return data


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    product_name: str
    quantity: int
    unit_price: Decimal
    status: OrderStatus
    created_at: datetime
    updated_at: datetime
