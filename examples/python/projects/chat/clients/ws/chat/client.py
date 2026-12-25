from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from clients.ws.base import BaseWSClient, open_socket
from clients.ws.chat.schema import IncomingEvent, OutgoingEvent


class ChatWSClient(BaseWSClient):
    async def send_chat_message_api(self, event: IncomingEvent) -> None:
        await self.send(event.model_dump_json())

    async def send_chat_message(self, text: str) -> IncomingEvent:
        event = IncomingEvent(text=text)
        await self.send_chat_message_api(event)
        return event

    async def receive_chat_event(self) -> OutgoingEvent:
        return OutgoingEvent.model_validate_json(await self.receive())


@asynccontextmanager
async def open_chat(user_id: UUID) -> AsyncIterator[ChatWSClient]:
    async with open_socket(f"/api/{user_id}") as socket:
        yield ChatWSClient(socket)
