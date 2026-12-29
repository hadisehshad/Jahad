from collections.abc import Sequence
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from jahad.models.order import Order, OrderStatus


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, skip: int = 0, limit: int | None = None) -> Sequence[Order]:
        query = select(Order).order_by(Order.id.desc()).offset(skip).limit(limit)
        return self.session.scalars(query).all()

    def get(self, order_id: int) -> Order | None:
        return self.session.get(Order, order_id)

    def count_by_status(self) -> dict[OrderStatus, int]:
        query = select(Order.status, func.count()).group_by(Order.status)
        return {status: count for status, count in self.session.execute(query)}

    def add(self, data: dict[str, Any]) -> Order:
        order = Order(**data)
        self.session.add(order)
        return self._save(order)

    def update(self, order: Order, data: dict[str, Any]) -> Order:
        for field, value in data.items():
            setattr(order, field, value)
        order.updated_at = func.now()
        return self._save(order)

    def delete(self, order: Order) -> None:
        self.session.delete(order)
        self.session.commit()

    def _save(self, order: Order) -> Order:
        self.session.commit()
        self.session.refresh(order)
        return order
