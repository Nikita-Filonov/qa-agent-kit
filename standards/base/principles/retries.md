---
rules:
  - Check whether a write took effect before repeating it after a timeout.
---

# What exactly will execute again?

A slow read and a lost response to a write require different recovery plans. Record the
operation, its identity and who controls repetition before increasing a retry count.

| Repeated unit         | What must be preserved                                     | Risk                                          |
| --------------------- | ---------------------------------------------------------- | --------------------------------------------- |
| Read of a projection  | Original entity, actor and deadline                        | Hiding a terminal error                       |
| Transport call        | Request semantics and permitted retry policy               | Duplicate effects after an ambiguous timeout  |
| Deliberate redelivery | Business identity and selected delivery variant            | Accidentally testing creation twice           |
| Whole test            | Independent attempt data and the original failure evidence | Reusing stale state or concealing instability |

## A response was lost

Suppose the order service persisted a POST and the connection closed before the client
received its ID. An automatic second POST can create another order. If the service guarantees
idempotency for a supplied key, reuse the same key and payload under the documented limits.
Otherwise reconcile by a supported lookup or report an uncertain outcome.

Client libraries, proxies and a runner can all repeat work. Count attempts where they reach
the controlled dependency. Two application attempts with three transport attempts each can
send six requests. Decide which layer owns the budget.

## Verify the policy

Make a controlled endpoint record the write and then lose its response. Inspect accepted
operations and resulting state independently. A duplicated request and a duplicated effect are
different findings. Compare with
[intentional replay][test-reservation-idempotency].

For a runner retry, retain the first failure, attempt IDs and cleanup evidence. Check the
actual process exit status. [Axiom attempts][retries] have specific
implications for Go results.

[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[retries]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/retries.md
