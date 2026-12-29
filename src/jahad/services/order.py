from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.models.book import Book
from jahad.models.order import OrderStatus
from jahad.models.user import User
from jahad.repositories.order import OrderRepository
from jahad.services.base import CrudService


class OrderService(CrudService):
    references = {"user_id": User, "book_id": Book}

    def stats(self) -> dict[str, int]:
        counts = self.repository.count_by_status()
        by_status = {status.value: counts.get(status, 0) for status in OrderStatus}
        return {"total": sum(counts.values()), **by_status}


def get_order_service(session: Annotated[Session, Depends(get_db)]) -> OrderService:
    return OrderService(OrderRepository(session))


ServiceDep = Annotated[OrderService, Depends(get_order_service)]
