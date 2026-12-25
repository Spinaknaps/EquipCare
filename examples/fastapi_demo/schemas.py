from typing import Literal

from pydantic import BaseModel, Field, field_validator


class RequestCreate(BaseModel):
    equipment_id: int = Field(gt=0)
    description: str = Field(min_length=1)
    priority: Literal["low", "medium", "high", "critical"]

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Описание не может быть пустым")

        return value


class RequestResponse(RequestCreate):
    id: int
    status: str