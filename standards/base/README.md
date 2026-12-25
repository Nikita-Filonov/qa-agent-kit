# Base standards

Start with the failure a passing test would rule out. A stock reservation, a published event
and a customer-visible order status require different observations even when they share an
order ID.

- Designing a new test? Choose the [boundary](levels/README.md),
  [expected result](principles/assertions.md) and
  [owner of each decision](architecture/responsibilities.md).
- Investigating a flaky test? Find the [first divergence](quality/debugging.md), then check
  [identity](principles/isolation.md), [waiting](principles/eventual-consistency.md) and
  [repeated operations](principles/retries.md).
- Reviewing an extraction? Compare [abstraction costs](architecture/abstraction-boundaries.md)
  and [behavior before and after](quality/refactoring.md).

Use [Python](../python/README.md) or [Go](../go/README.md) for the concrete lifetime and API
of a fixture. Return to [all standards](../README.md) for worked paths through the examples.

## Follow a decision across projects

- Trace [pytest selection](../python/pytest/markers.md) and [Axiom registration](../go/concepts/suites.md)
  before comparing [test levels](levels/README.md) or case counts.
- Compare [test structure](conventions/test-structure.md) with the
  [field checks](../python/concepts/assertions.md) a caller can reuse.
- Check when the observer starts in [Axiom](../go/concepts/fixtures.md#activate-a-dependency-before-the-trigger)
  and [pytest](../python/concepts/fixtures.md#follow-a-dependency-that-must-start-early).
- Compare the [scripted reader](../../examples/python/concepts/polling/README.md) with
  [deadline-based polling](../python/concepts/polling.md#match-assertions-to-the-reader-being-exercised).
- Contrast [runner retries](../go/concepts/retries.md) with a deliberate
  [replay](../../examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py).
- Follow [pytest](../python/integrations/ci.md) and [Go](../go/integrations/ci.md) job results through
  [Allure reporting](../go/integrations/allure.md).

## Architecture

| Standard                                                         | Decision                                             |
| ---------------------------------------------------------------- | ---------------------------------------------------- |
| [Responsibilities](architecture/responsibilities.md)             | Trace a stock reservation from inputs to proof       |
| [Dependencies](architecture/dependencies.md)                     | Keep construction and business checks out of clients |
| [Abstraction boundaries](architecture/abstraction-boundaries.md) | Choose a function, model, component or workflow      |

## Conventions

| Standard                                        | Decision                                                |
| ----------------------------------------------- | ------------------------------------------------------- |
| [Naming](conventions/naming.md)                 | Distinguish actor, target, operation and evidence       |
| [Test structure](conventions/test-structure.md) | Arrange one transition and check its consequences       |
| [Readability](conventions/readability.md)       | Expose consequential inputs and remove incidental noise |

## Test levels

| Standard                             | Decision                                                  |
| ------------------------------------ | --------------------------------------------------------- |
| [Overview](levels/README.md)         | Choose isolation, integration or a complete journey       |
| [Isolation](levels/isolation.md)     | Prove both an application response and the call it caused |
| [Integration](levels/integration.md) | Separate publication from processing                      |
| [End to end](levels/e2e.md)          | Separate acknowledgement from fulfillment                 |

## Engineering principles

| Standard                                                   | Decision                                                     |
| ---------------------------------------------------------- | ------------------------------------------------------------ |
| [Assertions](principles/assertions.md)                     | Distinguish independent inputs from server-assigned identity |
| [Test data](principles/test-data.md)                       | Model a case that survives two deliveries                    |
| [Isolation](principles/isolation.md)                       | Give every acquired object a cleanup owner                   |
| [Eventual consistency](principles/eventual-consistency.md) | Stop on the first meaningful result                          |
| [Retries](principles/retries.md)                           | Distinguish polling, redelivery and case retries             |
| [Parallelism](principles/parallelism.md)                   | Find collisions across workers, runs and shared systems      |
| [Mocking](principles/mocking.md)                           | Keep the behavior under test on the real call path           |

## Design, review and maintenance

| Standard                                     | Decision                                                       |
| -------------------------------------------- | -------------------------------------------------------------- |
| [Project setup](quality/project-setup.md)    | Prove discovery, behavior, diagnostics and cleanup             |
| [Discovery](quality/discovery.md)            | Identify the entry point, guarantees and verification commands |
| [Design](quality/design.md)                  | Select boundaries, controls and high-value variants            |
| [Adding a scenario](quality/add-scenario.md) | Trace a missing case through selection and evidence            |
| [Review](quality/review.md)                  | Separate correctness findings from style preferences           |
| [Debugging](quality/debugging.md)            | Separate missing evidence from a product failure               |
| [Refactoring](quality/refactoring.md)        | Compare inputs, execution order and failing checks             |
| [Reporting](quality/reporting.md)            | Reconcile selected cases, attempts, results and process status |
| [Coverage](quality/coverage.md)              | Distinguish execution, observation and defect detection        |
