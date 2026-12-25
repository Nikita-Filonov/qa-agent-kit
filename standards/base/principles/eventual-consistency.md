---
rules:
  - Wait for completion with a deadline. Check the outcome separately, including rejections.
---

# Which states justify another read?

A wait owns the decision to read again. The business check owns the expected outcome. Polling
until a comparison succeeds can turn an observable rejection into a timeout or hide it behind
a later success.

## Classify an observation

| Read for order A              | Decision in the Orders example                       |
| ----------------------------- | ---------------------------------------------------- |
| A is pending                  | Another read within budget                           |
| A is confirmed or rejected    | Return the decision immediately                      |
| B is pending                  | Surface the wrong identity                           |
| Forbidden or malformed result | Preserve the failure                                 |
| Reservation missing           | Retry only the documented “no decision yet” response |

A transition can be reversible in another system. If the requirement concerns stability,
specify a window and permitted transitions. The first matching value proves only that it was
observed once.

## Budget the whole operation

Use a monotonic deadline. Limit each blocking read to the remaining budget and cap the delay
between reads. A loop with three attempts and an unbounded request can still hang. A deadline
also needs a transport that observes it. Record the target, number of reads and last useful
observation. Avoid repeating raw payloads on every iteration.

## Proving absence

After replay, “still seven units” is expected both before the consumer sees the record and
after it handles a duplicate. First identify an observation that separates these moments.

In the
[Orders lab][orders-guide] the
warehouse handles valid records sequentially within each partition and commits their offsets
after the transaction. The test waits for the warehouse group to pass the specific replay
position, then checks the reservation and stock. A skipped invalid record can also advance
that position. See
[the three consumer paths][kafka].

When a service acknowledges work before it finishes, look for a completion event or a version
tied to the original request. If there is no such boundary, state what was absent and for how
long. A longer arbitrary delay still cannot establish completion.

Run the [scripted projection][polling-guide] with a
rejection followed by confirmation. Only the rejection should reach the caller. A retry of the
write is a separate [policy decision][retries].

[orders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/README.md#why-wait-for-the-commit
[kafka]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/clients/kafka.md#what-the-warehouse-actually-commits
[polling-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/polling/README.md
[retries]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/principles/retries.md
