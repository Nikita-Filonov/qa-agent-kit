from dataclasses import dataclass

import allure

from assertions.chat import assert_history, assert_joined
from clients.http.messages.schema import Message
from clients.http.users.schema import User
from clients.ws.chat.client import ChatWSClient


@dataclass(frozen=True)
class ChatRoom:
    sender: ChatWSClient
    receiver: ChatWSClient

    @allure.step("Check both chat histories and the receiver's join event")
    async def check_handshake(self, history: list[Message], receiver: User) -> None:
        assert_history(await self.sender.receive_chat_event(), history)
        assert_history(await self.receiver.receive_chat_event(), history)
        assert_joined(await self.sender.receive_chat_event(), receiver)
