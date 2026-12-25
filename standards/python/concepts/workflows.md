# Where does a sequence of dependent operations belong?

A workflow carries information from one operation into another or owns an ordering constraint.
A client executes one operation. A fixture can call the workflow and retain responsibility for
setup and teardown.

## Two participants and three messages

[python/projects/chat/workflows/chat.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/workflows/chat.py#L11-L20)

```python
@dataclass(frozen=True)
class ChatRoom:
    sender: ChatWSClient
    receiver: ChatWSClient

    @allure.step("Check both chat histories and the receiver's join event")
    async def check_handshake(self, history: list[Message], receiver: User) -> None:
        assert_history(await self.sender.receive_chat_event(), history)
        assert_history(await self.receiver.receive_chat_event(), history)
        assert_joined(await self.sender.receive_chat_event(), receiver)
```

The [room fixture][chat] receives a history
snapshot fetched over HTTP, then opens the sender and receiver in order. Each participant
reads one history message. The sender also receives the join notification. That accounts
for all three [WebSocket messages][websocket]. If the test tries to read the
join notification again, it waits for an event the workflow has already consumed.

This workflow verifies preparation because a message test needs a usable room. A case testing
the handshake itself should observe those messages directly. Do not let a prerequisite consume
the only evidence the test needs.

## Preserve the cause

If the first call fails, stop before issuing a dependent write. If it succeeds, use the ID it
returned. The [invitation exercise][workflows-guide]
checks the actual call arguments even when a stub returns a plausible invitation for every
request.

For simple setup stay with a fixture and one client call. For repeated reads define a
[polling predicate][polling]. For a reusable final business check see
[expectations][expectations].

[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/fixtures/chat.py
[websocket]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/clients/websocket.md
[workflows-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/workflows/README.md
[polling]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/polling.md
[expectations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/expectations.md
