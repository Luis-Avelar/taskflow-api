from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class OrganizationCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str = Field(
        min_length=1,
        max_length=200,
    )
    slug: str = Field(
        min_length=1,
        max_length=120,
        pattern=r"^(?:[a-z0-9]|[a-z0-9][a-z0-9-]*[a-z0-9])$",
    )


class OrganizationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime


class OrganizationListResponse(BaseModel):
    items: list[OrganizationRead]
    total: int = Field(ge=0)
    offset: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)


class OrganizationUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )
    slug: str | None = Field(
        default=None,
        min_length=1,
        max_length=120,
        pattern=r"^(?:[a-z0-9]|[a-z0-9][a-z0-9-]*[a-z0-9])$",
    )

    @model_validator(mode="before")
    @classmethod
    def validate_partial_update(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        if not data:
            raise ValueError(
                "At least one field must be provided."
            )

        if any(value is None for value in data.values()):
            raise ValueError(
                "Update fields may not be null."
            )

        return data
