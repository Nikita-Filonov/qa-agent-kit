---
rules:
  - Type public boundaries and validate external data before treating it as a domain model.
---

# Type the boundary the caller actually uses

Keep protocol objects available when status, metadata or raw bytes matter. Convert to a domain
value where a caller needs validated fields. A type annotation describes the interface.
Validate untrusted wire values at runtime.

## Distinguish failure channels

| Signature                        | Meaning to preserve                                      |
| -------------------------------- | -------------------------------------------------------- |
| `Response`                       | HTTP completed, including expected 4xx                   |
| `Message \| None`                | A Kafka poll can be idle. A broker error is exceptional  |
| `Iterator[Course]`               | A yielding fixture supplies one course and owns teardown |
| `AsyncIterator[ChatRoom]`        | Both sockets remain live across the test body            |
| `StockReserved \| StockRejected` | A valid result can include a refusal                     |

[Stock events][events] share an envelope
but only a rejection carries a reason. A union makes callers handle the branch. An
all-optional model admits impossible states unless separately validated. For generated types,
use the symbols from the selected stubs, including enum value types where available.

## Check structural assumptions

A [small protocol][invitations] is useful when
a workflow has a real client and a focused double. Avoid a protocol that repeats every method
of a library just to annotate one injected object.

Type-check with the correct interpreter and generated imports. Then feed an invalid response
through the actual decoder. A passing static check cannot establish field presence or JSON
coercion policy. See [schemas][schemas].

[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/schema/events.py
[invitations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/workflows/invitations.py
[schemas]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/schemas.md
