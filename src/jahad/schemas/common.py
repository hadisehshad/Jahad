from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
Id = Annotated[int, Field(gt=0, le=2_147_483_647)]
Price = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]


class InputSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PatchSchema(InputSchema):
    @model_validator(mode="before")
    @classmethod
    def reject_nulls(cls, data: Any) -> Any:
        if isinstance(data, dict) and any(value is None for value in data.values()):
            raise ValueError("Fields cannot be null")
        return data
