from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from jahad.schemas.user import UserCreate, UserRead, UserReplace, UserUpdate
from jahad.services.auth import require_admin
from jahad.services.idempotency import IdempotencyDep
from jahad.services.user import UserServiceDep

router = APIRouter(prefix="/api/users", tags=["users"],
                   dependencies=[Depends(require_admin)])

MAX_ID = 2_147_483_647
ItemId = Annotated[int, Path(ge=1, le=MAX_ID)]
NOT_FOUND = {404: {"description": "User not found"}, 409: {"description": "Duplicate or in use"}}
CONFLICT = {409: {"description": "Duplicate or in use"}}


@router.get("", response_model=list[UserRead], summary="List users, newest first")
def list_users(
    service: UserServiceDep,
    skip: Annotated[int, Query(ge=0, le=MAX_ID)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return service.list(skip, limit)


@router.get("/{item_id}", response_model=UserRead, responses=NOT_FOUND, summary="Get a user")
def get_user(item_id: ItemId, service: UserServiceDep):
    return service.get(item_id)


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED, summary="Create a user",
             responses=CONFLICT)
def create_user(data: UserCreate, service: UserServiceDep, idempotency: IdempotencyDep):
    return idempotency.create(service, data, UserRead)


@router.put("/{item_id}", response_model=UserRead, responses=NOT_FOUND, summary="Replace a user")
def replace_user(item_id: ItemId, data: UserReplace, service: UserServiceDep):
    return service.replace(item_id, data)


@router.patch("/{item_id}", response_model=UserRead, responses=NOT_FOUND, summary="Update some fields")
def update_user(item_id: ItemId, data: UserUpdate, service: UserServiceDep):
    return service.update(item_id, data)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    summary="Delete a user",
)
def delete_user(item_id: ItemId, service: UserServiceDep) -> None:
    service.delete(item_id)
