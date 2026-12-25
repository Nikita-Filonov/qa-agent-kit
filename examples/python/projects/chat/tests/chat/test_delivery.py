from uuid import uuid4

import allure
import pytest

from assertions.chat import assert_delivered, assert_echo, assert_empty_message_error
from clients.http.users.schema import User
from workflows.chat import ChatRoom


@pytest.mark.regression
@pytest.mark.websocket
@pytest.mark.chat
@allure.feature("Chat")
@allure.story("Delivery")
class TestDelivery:
    @allure.title("Sender and recipient see the same message")
    async def test_delivery(self, sender: User, room: ChatRoom) -> None:
        sent = await room.sender.send_chat_message(f"Review order {uuid4()}")

        received = await room.receiver.receive_chat_event()
        echo = await room.sender.receive_chat_event()
        assert_delivered(received, sender, sent)
        assert_echo(echo, received)

    @allure.title("A rejected empty message leaves the connection usable")
    async def test_recovery(self, sender: User, room: ChatRoom) -> None:
        await room.sender.send_chat_message("")
        assert_empty_message_error(await room.sender.receive_chat_event())

        sent = await room.sender.send_chat_message(f"Retry {uuid4()}")
        assert_delivered(await room.receiver.receive_chat_event(), sender, sent)
