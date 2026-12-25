# Who consumes the next WebSocket message?

A “send and wait for a message” helper assumes a reply is next. An already queued history or
join notification breaks that assumption. Model message I/O, domain decoding and participant
coordination separately.

[python/projects/chat/clients/ws/chat/client.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/clients/ws/chat/client.py#L9-L19)

```python
class ChatWSClient(BaseWSClient):
    async def send_chat_message_api(self, event: IncomingEvent) -> None:
        await self.send(event.model_dump_json())

    async def send_chat_message(self, text: str) -> IncomingEvent:
        event = IncomingEvent(text=text)
        await self.send_chat_message_api(event)
        return event

    async def receive_chat_event(self) -> OutgoingEvent:
        return OutgoingEvent.model_validate_json(await self.receive())
```

## Account for every expected read

| Phase                                     | Sender                       | Recipient                                             |
| ----------------------------------------- | ---------------------------- | ----------------------------------------------------- |
| Sender connects                           | Read initial history         | Disconnected                                          |
| Recipient connects                        | Observe who joined           | Read initial history                                  |
| Sender publishes                          | Observe echo                 | Observe delivery                                      |
| Sender submits empty text in a fresh case | Inspect the validation error | A subsequent valid message must still reach this peer |

The [handshake][chat] checks both
histories against a prior HTTP snapshot. The server has one shared room. Isolate it before
relying on that snapshot. The
[delivery check][test-delivery]
verifies the sender and content, then compares both envelopes including generated identity.

## Prove recovery on the same connection

[python/projects/chat/tests/chat/test_delivery.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/tests/chat/test_delivery.py#L26-L32)

```python
    @allure.title("A rejected empty message leaves the connection usable")
    async def test_recovery(self, sender: User, room: ChatRoom) -> None:
        await room.sender.send_chat_message("")
        assert_empty_message_error(await room.sender.receive_chat_event())

        sent = await room.sender.send_chat_message(f"Retry {uuid4()}")
        assert_delivered(await room.receiver.receive_chat_event(), sender, sent)
```

Chat promises recovery. The second send and its delivery catch an unexpected close
only when the client keeps the same connection. Automatic reconnection would hide it.

The next message on the recipient’s socket must contain the valid text. If the server
broadcast the empty message first, this check fails. The
[delivery case][test-delivery]
also checks the sender’s echo.

For protocols that require a disconnect, wait for the close on the original socket.
Check the documented close code and distinguish a peer close from a local timeout.
A successful new handshake proves only that a new connection was possible.

## Choose a reading policy

`recv()` returns a complete message even when it spans several WebSocket frames.

When order is contractual, let the next unexpected event fail. If independent events can
interleave, use one reader with a bounded correlation policy. Record skipped categories and do
not discard an error for the same operation. Define who owns unconsumed messages before
another operation starts.

Check the
[queued-message example][websocket-guide].
Returning the second message immediately would conceal a lost first message. Exercise a closed
connection separately from a silent one. Keep open, receive and close deadlines explicit. See
[websockets asyncio client](https://websockets.readthedocs.io/en/13.1/reference/asyncio/client.html).

[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/workflows/chat.py
[test-delivery]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/tests/chat/test_delivery.py
[websocket-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/websocket/README.md
