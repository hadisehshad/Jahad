from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from jahad.schemas.book import BookCreate, BookRead, BookReplace, BookUpdate
from jahad.services.auth import CurrentUser, current_user, require_admin
from jahad.services.idempotency import IdempotencyDep
from jahad.services.book import BookServiceDep

router = APIRouter(prefix="/api/books", tags=["books"],
                   dependencies=[Depends(current_user)])
ADMIN = [Depends(require_admin)]

MAX_ID = 2_147_483_647
ItemId = Annotated[int, Path(ge=1, le=MAX_ID)]
NOT_FOUND = {404: {"description": "Book not found"}, 409: {"description": "Duplicate or in use"}}
CONFLICT = {409: {"description": "Duplicate or in use"}}


@router.get("", response_model=list[BookRead], summary="List books, newest first")
def list_books(
    service: BookServiceDep,
    skip: Annotated[int, Query(ge=0, le=MAX_ID)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return service.list(skip, limit)


@router.get("/{item_id}", response_model=BookRead, responses=NOT_FOUND, summary="Get a book")
def get_book(item_id: ItemId, service: BookServiceDep):
    return service.get(item_id)


@router.post("", dependencies=ADMIN, response_model=BookRead, status_code=status.HTTP_201_CREATED, summary="Create a book",
             responses=CONFLICT)
def create_book(data: BookCreate, service: BookServiceDep, idempotency: IdempotencyDep,
                user: CurrentUser):
    data = data.model_copy(update={"created_by": data.created_by or user.id})
    return idempotency.create(service, data, BookRead)


@router.put("/{item_id}", dependencies=ADMIN, response_model=BookRead, responses=NOT_FOUND, summary="Replace a book")
def replace_book(item_id: ItemId, data: BookReplace, service: BookServiceDep):
    return service.replace(item_id, data)


@router.patch("/{item_id}", dependencies=ADMIN, response_model=BookRead, responses=NOT_FOUND, summary="Update some fields")
def update_book(item_id: ItemId, data: BookUpdate, service: BookServiceDep):
    return service.update(item_id, data)


@router.delete(
    "/{item_id}",
    dependencies=ADMIN,
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    summary="Delete a book",
)
def delete_book(item_id: ItemId, service: BookServiceDep) -> None:
    service.delete(item_id)
