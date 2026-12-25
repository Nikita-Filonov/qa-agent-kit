# Test WebSocket delivery

Use `python-write-websocket-tests`.

Test [event] using [protocol and participants]. Account for handshake messages, correlate
delivery with the send and verify only the ordering and echoes the contract guarantees.
For [invalid input], check the required close or prove recovery on the same connection.
Bound reads, close sockets and report the last confirmed event per participant.
