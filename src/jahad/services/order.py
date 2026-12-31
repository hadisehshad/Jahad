from collections.abc import Callable, Sequence
from typing import Annotated, Any

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.models.book import Book
from jahad.models.order import Order, OrderStatus
from jahad.models.user import User
from jahad.repositories.order import OrderRepository
from jahad.services.auth import CurrentUser, ForbiddenError
from jahad.services.base import CrudService, NotFoundError


class OrderService(CrudService):
    references = {"user_id": User, "book_id": Book}

    def __init__(self, repository: OrderRepository, user: User) -> None:
        super().__init__(repository)
        self.user = user

    def _own(self) -> dict[str, int]:
        return {} if self.user.is_admin else {"user_id": self.user.id}

    def list(self, skip: int = 0, limit: int | None = None) -> Sequence[Order]:
        return self.repository.list(skip, limit, **self._own())

    def get(self, item_id: int) -> Order:
        order = super().get(item_id)
        if not self.user.is_admin and order.user_id != self.user.id:
            raise NotFoundError("Order not found")
        return order

    def create(self, data: BaseModel, before_commit: Callable[[Any], None] | None = None) -> Any:
        values = data.model_dump()
        values["user_id"] = values["user_id"] or self.user.id
        if not self.user.is_admin and (
            values["user_id"] != self.user.id or values["status"] != OrderStatus.PENDING
        ):
            raise ForbiddenError
        values = self._checked(values)
        values["unit_price"] = self.repository.get(values["book_id"], Book).price
        return self.repository.add(values, before_commit)

    def replace(self, item_id: int, data: BaseModel) -> Any:
        return self._change(item_id, data.model_dump())

    def update(self, item_id: int, data: BaseModel) -> Any:
        return self._change(item_id, data.model_dump(exclude_unset=True))

    def delete(self, item_id: int) -> None:
        order = self.get(item_id)
        self._require_editable(order)
        self.repository.delete(order)

    def _require_editable(self, order: Order) -> None:
        if not self.user.is_admin and order.status != OrderStatus.PENDING:
            raise ForbiddenError

    def _change(self, order_id: int, changes: dict[str, Any]) -> Any:
        order = self.get(order_id)
        self._require_editable(order)
        if not self.user.is_admin and (
            changes.get("user_id", self.user.id) != self.user.id
            or changes.get("status", order.status) not in (order.status, OrderStatus.CANCELLED)
        ):
            raise ForbiddenError
        changes = self._checked(changes)
        if changes.get("book_id", order.book_id) != order.book_id:
            changes["unit_price"] = self.repository.get(changes["book_id"], Book).price
        return self.repository.update(order, changes) if changes else order

    def stats(self) -> dict[str, int]:
        counts = self.repository.count_by_status(**self._own())
        by_status = {status.value: counts.get(status, 0) for status in OrderStatus}
        return {"total": sum(counts.values()), **by_status}


def get_order_service(
    session: Annotated[Session, Depends(get_db)], user: CurrentUser
) -> OrderService:
    return OrderService(OrderRepository(session), user)


ServiceDep = Annotated[OrderService, Depends(get_order_service)]
