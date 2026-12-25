---
rules:
  - Isolate mutable records, queues and output paths across concurrent cases.
---

# Can two copies of the same test run together?

Draw two executions of the same case, including setup and teardown. Underline every value
either copy writes, deletes, consumes or resets. A new process protects only process-local
memory.

## Choose the partition by the contested resource

| Resource         | Candidate partition                            | Residual risk                              |
| ---------------- | ---------------------------------------------- | ------------------------------------------ |
| Product          | Fresh SKU per case                             | A suite-wide reset deletes the other SKU   |
| Broker records   | Independent observer positions and correlation | Workers can still read unrelated records   |
| HTTP stub        | Separate instance or scoped rules              | A shared request log includes another test |
| Chat             | Dedicated room or server                       | A new user still joins the shared room     |
| Report artifacts | Run, worker and attempt path                   | Retries overwrite the original trace       |

In [Orders][products] a new SKU lets two
cases claim the same numerical starting balance safely. In
[Chat][chat-guide] history and join notifications are
global. Run the conversation cases sequentially on a dedicated server until the room itself is
partitioned.

## Test the dangerous overlap

Pause A after preparation. Start B, let B finish and clean up, then resume A. A should still
read its own entity. Reverse the order. A lock around setup alone cannot protect an
observation that occurs after the lock is released.

If a scarce shared dependency truly requires exclusive access, serialize its entire use
through cleanup. Keep unrelated suites parallel. Measure resource limits before adding more
workers. See [pytest workers][parallelism] and
[Go scheduling][concepts-parallelism].

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
[chat-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/README.md
[parallelism]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/parallelism.md
[concepts-parallelism]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/parallelism.md
