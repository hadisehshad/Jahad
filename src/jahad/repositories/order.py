from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from jahad.models.order import Order, OrderStatus
from jahad.repositories.base import CrudRepository


class OrderRepository(CrudRepository):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Order)

    def count_by_status(self) -> dict[OrderStatus, int]:
        query = select(Order.status, func.count()).group_by(Order.status)
        return {status: count for status, count in self.session.execute(query)}

    def update(self, item: Order, data: dict[str, Any]) -> Order:
        item.updated_at = func.now()
        return super().update(item, data)
