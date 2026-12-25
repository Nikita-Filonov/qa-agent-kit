---
rules:
  - Match async fixture lifetimes to the configured event loop scope and pytest plugin mode.
---

# Who owns the event loop and each open connection?

Check the project’s pytest plugin, execution mode and loop scope before adding an async
fixture. [Chat][pytest] uses automatic discovery
and a function-scoped default fixture loop. In strict pytest-asyncio mode use the supported
async fixture decorator and mark the relevant tests. Preserve an existing AnyIO arrangement
when the project uses one.

## Acquire in order and unwind on partial failure

[python/projects/chat/fixtures/chat.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/fixtures/chat.py#L23-L28)

```python
@pytest.fixture
async def room(sender: User, receiver: User, history: list[Message]) -> AsyncIterator[ChatRoom]:
    async with open_chat(sender.id) as author, open_chat(receiver.id) as reader:
        chat = ChatRoom(sender=author, receiver=reader)
        await chat.check_handshake(history, receiver)
        yield chat
```

The receiver enters after the sender. If the second connection fails, the first context exits.
If the handshake fails, both connections close even though the fixture never yields. The
[workflow][chat] knows which socket
receives the join notification. Resource ownership remains with the context managers.

A session-scoped client that captures a loop cannot safely outlive that loop. Select a
compatible lifetime for its creation, all users and disposal, or narrow the fixture. Sharing
immutable settings is often easier than sharing an open connection.

## Diagnose an intermittent hang

Identify which coroutine owns each read. Two readers on one connection can consume each
other’s messages or violate the library contract. Cancel and await owned background tasks
before closing the connection. Propagate cancellation after cleanup. Avoid nesting
`asyncio.run` inside a running test loop.

When a second connection fails during setup, the first one still needs to close on its own
loop. Check the server’s active connection count after teardown. A warning about a closed
event loop can surface much later, when Python collects the abandoned client. Check
[pytest-asyncio concepts](https://pytest-asyncio.readthedocs.io/en/stable/concepts.html)
against the installed version.

[pytest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/pytest.ini
[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/workflows/chat.py
