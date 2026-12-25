from enum import StrEnum
from typing import Literal

from clients.http.messages.schema import Message
from clients.http.users.schema import User
from clients.schema import BaseSchema


class EventType(StrEnum):
    MESSAGE = "message"
    HISTORY = "history"
    JOINED = "user_joined"
    LEFT = "user_left"
    ERROR = "error"


class IncomingEvent(BaseSchema):
    type: Literal["message"] = "message"
    text: str


class OutgoingEvent(BaseSchema):
    type: EventType
    user: User | None
    message: Message | None
    history: list[Message] | None
    detail: str | None
