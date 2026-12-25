from uuid import UUID, uuid4

from pydantic import AwareDatetime, Field

from clients.schema import BaseSchema


class CreateUserRequest(BaseSchema):
    id: UUID = Field(default_factory=uuid4)
    username: str = Field(min_length=1, max_length=32)


class User(BaseSchema):
    id: UUID
    username: str
    created_at: AwareDatetime
