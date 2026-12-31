from hashlib import sha256
from typing import Annotated, Any

from fastapi import Depends, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.models.idempotency import IdempotencyRecord
from jahad.services.auth import CurrentUser
from jahad.services.base import CrudService, InvalidReferenceError


class Idempotency:
    def __init__(self, session: Session, path: str, key: str | None) -> None:
        self.session = session
        self.key = f"{path}:{key}" if key else None

    def create(self, service: CrudService, data: BaseModel, schema: type[BaseModel]) -> Any:
        if self.key is None:
            return service.create(data)

        request_hash = sha256(data.model_dump_json().encode()).hexdigest()
        record = self.session.get(IdempotencyRecord, self.key)
        if record:
            if record.request_hash != request_hash:
                raise InvalidReferenceError("Idempotency-Key was already used with different data")
            return JSONResponse(record.response, 201, headers={"Idempotent-Replayed": "true"})

        record = IdempotencyRecord(key=self.key, request_hash=request_hash)
        self.session.add(record)
        self.session.flush()

        def save_response(item: Any) -> None:
            record.response = schema.model_validate(item).model_dump(mode="json")

        return service.create(data, before_commit=save_response)


def get_idempotency(
    request: Request,
    session: Annotated[Session, Depends(get_db)],
    user: CurrentUser,
    idempotency_key: Annotated[str | None, Header(min_length=1, max_length=200)] = None,
) -> Idempotency:
    return Idempotency(session, f"{user.id}:{request.url.path}", idempotency_key)


IdempotencyDep = Annotated[Idempotency, Depends(get_idempotency)]
