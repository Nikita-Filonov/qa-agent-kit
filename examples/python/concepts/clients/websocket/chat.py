import asyncio
from typing import Literal

from pydantic import BaseModel, ConfigDict
from websockets.asyncio.client import ClientConnection


class ChatMessage(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    type: Literal["message"]
    text: str


class ChatClient:
    def __init__(self, socket: ClientConnection, timeout: float) -> None:
        self.socket = socket
        self.timeout = timeout

    async def send_message_api(self, message: ChatMessage) -> None:
        async with asyncio.timeout(self.timeout):
            await self.socket.send(message.model_dump_json())

    async def receive_message(self) -> ChatMessage:
        async with asyncio.timeout(self.timeout):
            payload = await self.socket.recv()
        return ChatMessage.model_validate_json(payload)
