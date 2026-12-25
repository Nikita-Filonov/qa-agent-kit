# What claim does each passing test support?

A request hitting an endpoint proves reachability under those inputs. A claim about an effect
also needs an observation that can contradict it. Record each guarantee with its strongest
available evidence.

| Example                                | Supported claim                           | Open question                 |
| -------------------------------------- | ----------------------------------------- | ----------------------------- |
| [Tasks][test-tasks]                    | The right DELETE and DOM update occur     | Is deletion durable?          |
| [Chat][test-delivery]                  | Both sockets receive the same message     | Does history survive restart? |
| [Users][rename-test]                   | HTTP and RPC agree on the updated profile | Can another actor access it?  |
| [Orders][test-reservation-idempotency] | Reservation and stock survive replay      | Was the replay skipped?       |

## Verify inclusion

Compare expected case IDs with collection, execution and report entries. Removing an
[Axiom registration][suites-guide] can leave the package green. A pytest marker expression
can silently exclude required cases.

For each behavior, record three facts separately.

- **Reachability.** Does the real decision run, or does a double supply its result?
- **Observation.** Which assertion fails if that decision is wrong?
- **Execution.** Did a selected attempt reach the assertion on this build? A setup failure
  leaves it untested. With source alone, execution is unknown.

For example, a routed Tasks test can verify a DELETE request even if no backend runs.
A skipped live test may contain the missing storage check. Its presence in source and the
absence of a storage result on this build are both relevant.

Define the denominator before reporting a percentage. Distinct operations, decisions, protocol
variants and executed lines answer different questions. Record exclusions, skips and
unavailable dependencies separately. A test repeated four times remains one behavioral
guarantee unless the variants exercise distinct risks.

## Count claims that survive a weaker implementation

In the [four-row matrix][products], every
row can execute the branch that decides whether to seed stock. Replacing `initial is not None`
with `bool(initial)` still yields the same answer for 10, 1, 2 and `None`. Covering both
branches does not distinguish those two predicates. A single new row with `initial=0` does.

Map that row to the [consumers of the matrix][add-scenario].
Three additional collected nodes now cover one additional input partition at three boundaries.
Keep both numbers when explaining the gain.

## Prioritize the next case

Choose a plausible high-impact defect that all current observations would miss. Prefer an
inexpensive controlled variant if it distinguishes that failure. Name the boundary the new
check reaches and the next failure that would still escape it.

[test-tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tests/tasks/test_tasks.py
[test-delivery]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/tests/chat/test_delivery.py
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[suites-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/suites/README.md
[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[add-scenario]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/add-scenario.md#check-who-inherits-the-change
