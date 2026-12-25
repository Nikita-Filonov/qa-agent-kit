# Chat · HTTP and WebSocket

[Registration tests](tests/users/test_registration.py) read back the original
profile after a conflicting registration. [Delivery tests](tests/chat/test_delivery.py)
compare the sender’s echo with the recipient’s message. After the server rejects
an empty message, the sender tries again on the same connection.

## Start the server

Use a dedicated process. All connections share one room. Run the tests sequentially
with no other chat clients connected.

```bash
git clone https://github.com/Nikita-Filonov/websocket-api-tests.git target
git -C target switch --detach 00df900198f603f19da3e0c3f73beff9ca133571
cd target
uv run --no-project --isolated --python 3.12 --with-requirements ../server.txt \
  python -m uvicorn app.main:app --host 127.0.0.1 --port 8100
```

## Run the tests

Open a second terminal in this example’s directory. Point both clients at the
same local server so they see the same room.

```bash
CHAT_HTTP_URL=http://127.0.0.1:8100 CHAT_WS_URL=ws://127.0.0.1:8100 \
  uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt \
  python -m pytest -q
```

Use `-m http` or `-m websocket` to select a protocol. The [room fixture](fixtures/chat.py)
opens both sockets. The [handshake](workflows/chat.py) compares each participant’s
history with the same HTTP snapshot, then checks that the sender saw the recipient join.
The [event assertions](assertions/chat.py) also check fields that must be null.
Stop the server with Ctrl+C to discard the room.

Based on [python-api-tests](https://github.com/Nikita-Filonov/python-api-tests) and
[websocket-api-tests](https://github.com/Nikita-Filonov/websocket-api-tests).
