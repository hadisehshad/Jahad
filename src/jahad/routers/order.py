from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from jahad.schemas.order import OrderCreate, OrderRead, OrderReplace, OrderUpdate
from jahad.services.idempotency import IdempotencyDep
from jahad.services.order import ServiceDep

router = APIRouter(prefix="/api/orders", tags=["orders"])

MAX_ID = 2_147_483_647
OrderId = Annotated[int, Path(ge=1, le=MAX_ID)]
NOT_FOUND = {404: {"description": "Order not found"}, 409: {"description": "Duplicate or in use"}}
CONFLICT = {409: {"description": "Duplicate or in use"}}


@router.get("", response_model=list[OrderRead], summary="List orders, newest first")
def list_orders(
    service: ServiceDep,
    skip: Annotated[int, Query(ge=0, le=MAX_ID)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return service.list(skip, limit)


@router.get("/{order_id}", response_model=OrderRead, responses=NOT_FOUND, summary="Get an order")
def get_order(order_id: OrderId, service: ServiceDep):
    return service.get(order_id)


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED, summary="Create an order",
             responses=CONFLICT)
def create_order(data: OrderCreate, service: ServiceDep, idempotency: IdempotencyDep):
    return idempotency.create(service, data, OrderRead)


@router.put("/{order_id}", response_model=OrderRead, responses=NOT_FOUND, summary="Replace an order")
def replace_order(order_id: OrderId, data: OrderReplace, service: ServiceDep):
    return service.replace(order_id, data)


@router.patch("/{order_id}", response_model=OrderRead, responses=NOT_FOUND, summary="Update some fields")
def update_order(order_id: OrderId, data: OrderUpdate, service: ServiceDep):
    return service.update(order_id, data)


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    summary="Delete an order",
)
def delete_order(order_id: OrderId, service: ServiceDep) -> None:
    service.delete(order_id)
