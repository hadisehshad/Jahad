from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.models.order import Order, OrderStatus
from jahad.repositories.order import OrderRepository
from jahad.schemas.order import OrderCreate, OrderReplace, OrderUpdate


class OrderNotFoundError(Exception):
    pass


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self.repository = repository

    def list(self, skip: int = 0, limit: int | None = None) -> Sequence[Order]:
        return self.repository.list(skip, limit)

    def get(self, order_id: int) -> Order:
        order = self.repository.get(order_id)
        if order is None:
            raise OrderNotFoundError
        return order

    def stats(self) -> dict[str, int]:
        counts = self.repository.count_by_status()
        by_status = {status.value: counts.get(status, 0) for status in OrderStatus}
        return {"total": sum(counts.values()), **by_status}

    def create(self, data: OrderCreate) -> Order:
        return self.repository.add(data.model_dump())

    def replace(self, order_id: int, data: OrderReplace) -> Order:
        return self.repository.update(self.get(order_id), data.model_dump())

    def update(self, order_id: int, data: OrderUpdate) -> Order:
        order = self.get(order_id)
        changes = data.model_dump(exclude_unset=True)
        return self.repository.update(order, changes) if changes else order

    def delete(self, order_id: int) -> None:
        self.repository.delete(self.get(order_id))


def get_order_service(session: Annotated[Session, Depends(get_db)]) -> OrderService:
    return OrderService(OrderRepository(session))


ServiceDep = Annotated[OrderService, Depends(get_order_service)]
