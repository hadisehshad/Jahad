from collections.abc import Callable, Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from jahad.core.database import Base


class CrudRepository:
    def __init__(self, session: Session, model: type[Base]) -> None:
        self.session = session
        self.model = model

    def list(self, skip: int = 0, limit: int | None = None, **filters: Any) -> Sequence[Any]:
        query = select(self.model).filter_by(**filters).order_by(self.model.id.desc()).offset(skip).limit(limit)
        return self.session.scalars(query).all()

    def get(self, item_id: int, model: type[Base] | None = None) -> Any:
        return self.session.get(model or self.model, item_id)

    def add(self, data: dict[str, Any], before_commit: Callable[[Any], None] | None = None) -> Any:
        item = self.model(**data)
        self.session.add(item)
        if before_commit:
            self.session.flush()
            self.session.refresh(item)
            before_commit(item)
        return self._save(item)

    def update(self, item: Any, data: dict[str, Any]) -> Any:
        for field, value in data.items():
            setattr(item, field, value)
        return self._save(item)

    def delete(self, item: Any) -> None:
        self.session.delete(item)
        self.session.commit()

    def _save(self, item: Any) -> Any:
        self.session.commit()
        self.session.refresh(item)
        return item
