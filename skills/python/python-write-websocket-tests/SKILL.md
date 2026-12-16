---
name: python-write-websocket-tests
description: "Write Python asynchronous WebSocket tests for connection lifecycle, event ordering, delivery and error behavior using typed clients and pytest fixtures."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Write Python WebSocket tests

Read the event contract and existing transport client, typed event models, fixtures and
async runner settings. Identify messages sent automatically on connection before deciding
which received event corresponds to the action under test.

## Model a conversation

Specify participants, identities, initial state, action, recipient and expected event.
Keep connection/send/receive in the transport layer and event serialization in the domain
client. Retain raw methods for malformed-message tests. Reuse HTTP clients for prerequisite
users when that is the established setup path.

Match events by type and correlation where the protocol supports it. Assert ordering only
when guaranteed by the protocol. Bound waits with the project's timeout mechanism and
retain observed events for failure diagnostics. Do not silently discard error events or
wait indefinitely for the desired type.

Keep socket creation and closure together in async fixtures with try/finally. Respect event
loop scopes. Separate sockets and scenario data across tests; resetting a global chat store
is unsuitable for concurrent tests against that same store.

## Assert and verify

Check the intended recipient, sender identity, payload and required lifecycle events.
For server-generated IDs or timestamps, verify format/presence and required relationships;
copying them into expected values does not validate them. A successful send alone does not
prove delivery. An absence check needs a defined observation window and protocol rationale.

Run the scenario, related lifecycle cases and cleanup. Return observed behavior, actual
commands and any unverified timing or service assumptions.
