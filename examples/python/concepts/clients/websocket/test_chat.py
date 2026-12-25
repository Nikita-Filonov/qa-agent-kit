import json
from unittest.mock import Mock

from websockets.asyncio.client import ClientConnection

from clients.websocket.chat import ChatClient, ChatMessage


async def test_receive_messages_in_arrival_order() -> None:
    socket = Mock(spec=ClientConnection)
    socket.recv.side_effect = [
        '{"type":"message","text":"first"}',
        '{"type":"message","text":"second"}',
    ]
    client = ChatClient(socket, timeout=1)

    await client.send_message_api(ChatMessage(type="message", text="second"))

    socket.send.assert_awaited_once()
    assert json.loads(socket.send.await_args.args[0]) == {"type": "message", "text": "second"}
    assert await client.receive_message() == ChatMessage(type="message", text="first")
    assert await client.receive_message() == ChatMessage(type="message", text="second")
