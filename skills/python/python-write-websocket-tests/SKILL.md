---
name: python-write-websocket-tests
description: "Write Python async WebSocket tests in pytest for handshakes, delivery across peers, protocol errors, recovery and disconnects."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Test a WebSocket conversation

Write the expected conversation in order for each participant. Include automatic messages
such as history, joins and acknowledgements. Identify the sender, intended recipient,
correlation field and any ordering the protocol actually guarantees.

## Establish the starting position

Build distinct identities with existing fixtures. Keep connection options and frame I/O
in the transport, message encoding and decoding in the
[typed client](standards/python/concepts/clients/websocket.md). Keep a raw path for invalid
frames. Match the project's [async fixture scopes](standards/python/pytest/async-execution.md).

Connect all required peers before the trigger. In the [Chat handshake](examples/python/projects/chat/workflows/chat.py),
both users receive history, but only the first sees the second join. Verify those events
before interpreting the next one as the result of a send.

## Observe the promised events

Send once. Bound the entire observation with a deadline. Match messages by type and
identity when interleaving is allowed. Use the [queued message test](examples/python/concepts/clients/websocket/test_chat.py)
to check read order. Record unexpected errors and a short sanitized history. An unrelated
message must not restart the timeout.

In the [Chat cases](examples/python/projects/chat/tests/chat/test_delivery.py), check payload
and sender against the input. Match the promised echo by server-assigned ID. For a
recoverable error, send a valid message on the same connection and observe delivery.
For a required disconnect, assert the close code before any automatic reconnect.

For absence, justify the observation window or use a protocol barrier. Close sockets
and join background readers even on failure. Run the affected lifecycle cases and
report the last confirmed event for each peer.
