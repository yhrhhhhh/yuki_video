import uuid

from pydantic import BaseModel, ConfigDict, field_validator


class ORMResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    @field_validator("*", mode="before")
    @classmethod
    def stringify_uuids(cls, value):
        if isinstance(value, uuid.UUID):
            return str(value)
        return value
