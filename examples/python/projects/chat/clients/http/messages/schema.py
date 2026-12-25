from uuid import UUID

from pydantic import AwareDatetime

from clients.schema import BaseSchema


class Message(BaseSchema):
    id: UUID
    user_id: UUID
    username: str
    text: str
    created_at: AwareDatetime
