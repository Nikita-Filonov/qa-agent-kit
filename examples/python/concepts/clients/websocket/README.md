# Which message should the client return first?

The test sends “second” while “first” is already queued. Each call to
`receive_message` reads one complete message, so the caller gets “first” and then
“second”. A client that waits for its own echo would lose the queued message.

[Implementation](chat.py) · [Test](test_chat.py) · [Full project][client]

Run from `examples/python/concepts` after [setup](../../SETUP.md).

```bash
python -m pytest -q clients/websocket
```

**Try it.** Discard the first `recv()` result. The first assertion now gets “second”.
See how the [room handshake][chat] handles two sockets.

[client]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/clients/ws/chat/client.py
[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/workflows/chat.py
