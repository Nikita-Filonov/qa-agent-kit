from collections.abc import AsyncIterator
from http import HTTPStatus

import pytest
from httpx import AsyncClient
from pydantic import TypeAdapter

from assertions.http import assert_status_code
from clients.http.messages.client import MessagesHTTPClient
from clients.http.messages.schema import Message
from clients.http.users.schema import User
from clients.ws.chat.client import open_chat
from workflows.chat import ChatRoom


@pytest.fixture
async def history(http_client: AsyncClient) -> list[Message]:
    response = await MessagesHTTPClient(http_client).get_messages_api()
    assert_status_code(response, HTTPStatus.OK)
    return TypeAdapter(list[Message]).validate_json(response.content)


@pytest.fixture
async def room(sender: User, receiver: User, history: list[Message]) -> AsyncIterator[ChatRoom]:
    async with open_chat(sender.id) as author, open_chat(receiver.id) as reader:
        chat = ChatRoom(sender=author, receiver=reader)
        await chat.check_handshake(history, receiver)
        yield chat
