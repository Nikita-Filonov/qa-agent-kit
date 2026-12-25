from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class CreateUserRequest(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")
    id: UUID = Field(default_factory=uuid4)
    username: str = "reader"


class User(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")
    id: UUID
    username: str
    created_at: AwareDatetime
