from collections.abc import Callable, Sequence
from typing import Any

from pydantic import BaseModel

from jahad.repositories.base import CrudRepository


class NotFoundError(Exception):
    pass


class InvalidReferenceError(Exception):
    pass


class CrudService:
    references: dict[str, type] = {}

    def __init__(self, repository: CrudRepository) -> None:
        self.repository = repository

    def list(self, skip: int = 0, limit: int | None = None) -> Sequence[Any]:
        return self.repository.list(skip, limit)

    def get(self, item_id: int) -> Any:
        item = self.repository.get(item_id)
        if item is None:
            raise NotFoundError(f"{self.repository.model.__name__} not found")
        return item

    def create(self, data: BaseModel, before_commit: Callable[[Any], None] | None = None) -> Any:
        return self.repository.add(self._checked(data.model_dump()), before_commit)

    def replace(self, item_id: int, data: BaseModel) -> Any:
        item = self.get(item_id)
        return self.repository.update(item, self._checked(data.model_dump()))

    def update(self, item_id: int, data: BaseModel) -> Any:
        item = self.get(item_id)
        changes = self._checked(data.model_dump(exclude_unset=True))
        return self.repository.update(item, changes) if changes else item

    def delete(self, item_id: int) -> None:
        self.repository.delete(self.get(item_id))

    def _checked(self, data: dict[str, Any]) -> dict[str, Any]:
        for field, model in self.references.items():
            if field in data and self.repository.get(data[field], model) is None:
                raise InvalidReferenceError(f"{field}: no {model.__name__} with id {data[field]}")
        return data
