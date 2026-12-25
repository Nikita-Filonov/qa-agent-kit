# Which boundary exposes the defect?

Start with a fault you could explain to a teammate. Draw the shortest path that still passes
through the faulty behavior. A test can use HTTP at any of these levels.

| Fault                                                              | Keep real                               | Control or bypass                         | Read next                     |
| ------------------------------------------------------------------ | --------------------------------------- | ----------------------------------------- | ----------------------------- |
| A pricing timeout becomes a 500                                    | Checkout error mapping                  | Pricing transport                         | [Isolation](isolation.md)     |
| An order is published under the wrong key                          | Order endpoint, publisher, broker       | Downstream reaction is outside this claim | [Integration](integration.md) |
| The warehouse reserves stock but the customer sees pending forever | Order submission through final decision | Seed only the precondition                | [End to end](e2e.md)          |

## Record the claim

For each boundary, record the trigger, real participants, controlled responses, final
observable and excluded risk. Use the project’s own level names when they differ. A test name
or directory cannot establish which dependencies ran.

For instance, [Tasks](../../../examples/python/projects/tasks-ui/README.md) runs the real
browser application with an intercepted API. It can catch a stale row after deletion. It
cannot expose a database transaction that rolls back after a successful DELETE.

## Check whether a smaller test is enough

Move one dependency behind a controlled response in your design. If doing so also removes the
defect you need to expose, retain that participant. Otherwise use the smaller check for
variants and reserve a full journey for the remaining wiring risk. Compare the
[coverage claims](../quality/coverage.md) of the resulting tests.
