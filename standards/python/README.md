# Python standards

Start from the nearest test of the same operation. Identify the pytest root and selected
dependencies before copying a fixture or an async marker. The
[focused examples](../../examples/python/concepts/README.md) run on Python 3.12. Each project
has its own environment and dependency pins.

| Project                                                         | Trace this behavior                       | Decision                                                    |
| --------------------------------------------------------------- | ----------------------------------------- | ----------------------------------------------------------- |
| [Orders](../../examples/python/projects/orders/README.md)       | Duplicate delivery and unchanged stock    | [When to read after replay](concepts/clients/kafka.md)      |
| [Chat](../../examples/python/projects/chat/README.md)           | Two sockets sharing one conversation      | [Who reads the next message](concepts/clients/websocket.md) |
| [Checkout](../../examples/python/projects/checkout/README.md)   | Invalid quantity triggers no price lookup | [Where to record attempted calls](concepts/mocks.md)        |
| [Courses](../../examples/python/projects/courses/README.md)     | A server-created course must be removed   | [When teardown becomes possible](concepts/fixtures.md)      |
| [Tasks](../../examples/python/projects/tasks-ui/README.md)      | Deleting one of two similar rows          | [Which object owns the controls](ui/components.md)          |
| [Chat load](../../examples/python/projects/chat-load/README.md) | One registration per virtual user         | [How pacing changes request volume](load/workload.md)       |

For shared design decisions see [Base](../base/README.md). For other languages and maintenance
see [all standards](../README.md).

## Frequent decisions

- An event goes missing. Check
  [observer setup](concepts/fixtures.md#follow-a-dependency-that-must-start-early) and
  [record selection](concepts/clients/kafka.md#decide-what-to-do-with-a-suspicious-record).
- A rejection takes ten seconds. Trace the
  [stop condition](concepts/polling.md#exercise-the-boundary-of-the-budget) and
  [wait ownership](concepts/expectations.md#should-a-wait-move-into-a-check).
- A create response is incomplete. Identify
  [trusted fields](concepts/clients/grpc.md#decide-which-parts-of-a-snapshot-are-trustworthy)
  and [clean up after failed setup](concepts/fixtures.md#a-failure-before-yield).
- Deletion hides the wrong task. Check
  [row scope](ui/components.md#preserve-scope-when-a-control-repeats) and
  [refresh behavior](ui/pages.md#expose-a-missed-refresh).
- A scenario needs two users. Compare [named actors](concepts/factories.md#two-known-actors)
  with a [fixture returning a creator](concepts/factories.md#a-fixture-can-return-a-creator).

## Architecture

| Standard                                                     | Decision                                                |
| ------------------------------------------------------------ | ------------------------------------------------------- |
| [Project structure](architecture/project-structure.md)       | Set up one runnable path and keep domains discoverable  |
| [Package organization](architecture/package-organization.md) | Keep protocol, preparation and verification independent |
| [File organization](architecture/file-organization.md)       | Separate operations that change for different reasons   |
| [Dependencies](architecture/dependencies.md)                 | Keep the dependency graph visible at construction       |

## Conventions

| Standard                                | Decision                                                |
| --------------------------------------- | ------------------------------------------------------- |
| [Naming](conventions/naming.md)         | Differentiate raw calls, typed results and observations |
| [Typing](conventions/typing.md)         | Distinguish an absent result from an invalid response   |
| [Code style](conventions/code-style.md) | Choose functions, classes and readable local helpers    |

## pytest

| Standard                                     | Decision                                                  |
| -------------------------------------------- | --------------------------------------------------------- |
| [Configuration](pytest/configuration.md)     | Find the effective configuration and plugin graph         |
| [Markers](pytest/markers.md)                 | Select risk, level or protocol without duplicating tests  |
| [Parametrization](pytest/parametrization.md) | Select test parameters or fixture parameters deliberately |
| [Async execution](pytest/async-execution.md) | Align async fixtures with the selected runtime            |

## Concepts

| Standard                                   | Decision                                                             |
| ------------------------------------------ | -------------------------------------------------------------------- |
| [Fixtures](concepts/fixtures.md)           | Choose a scope, a factory and a failure-safe cleanup point           |
| [Schemas](concepts/schemas.md)             | Model request intent separately from response validity               |
| [Factories](concepts/factories.md)         | Separate client construction, fixture lifetime and repeated creation |
| [Builders](concepts/builders.md)           | Map one intent to two transport contracts                            |
| [Test data](concepts/test-data.md)         | Choose locals, immutable cases and generated inputs                  |
| [Assertions](concepts/assertions.md)       | Compare the contract in dependency order                             |
| [Expectations](concepts/expectations.md)   | Compose reads and comparisons for one business outcome               |
| [Workflows](concepts/workflows.md)         | Keep preparation, observation and the trigger distinguishable        |
| [Polling](concepts/polling.md)             | Budget each read and return the first terminal observation           |
| [Mocks](concepts/mocks.md)                 | Record outbound requests before returning or raising                 |
| [Configuration](concepts/configuration.md) | Validate endpoints and units before opening resources                |
| [Parallelism](concepts/parallelism.md)     | Choose identities across processes and repeated cases                |
| [Reporting](concepts/reporting.md)         | Retain enough evidence to distinguish transport and behavior         |

## Protocol clients

| Standard                                   | Decision                                                          |
| ------------------------------------------ | ----------------------------------------------------------------- |
| [Overview](concepts/clients/README.md)     | Pick the return type before choosing the abstraction              |
| [HTTP](concepts/clients/http.md)           | Choose between a raw response and a typed setup method            |
| [gRPC](concepts/clients/grpc.md)           | Separate transport errors, domain refusal and missing data        |
| [WebSocket](concepts/clients/websocket.md) | Keep ordering and correlation in the conversation                 |
| [Kafka](concepts/clients/kafka.md)         | Separate publication, correlation, replay and business completion |

## Browser automation

| Standard                                     | Decision                                                 |
| -------------------------------------------- | -------------------------------------------------------- |
| [Elements](ui/elements.md)                   | Resolve dynamic locators and centralize common actions   |
| [Components](ui/components.md)               | Compose controls and keep repeated instances independent |
| [Pages](ui/pages.md)                         | Compose a screen and scope state checks                  |
| [Locators](ui/locators.md)                   | Choose a role, a test ID or an explicit position         |
| [Browser lifecycle](ui/browser-lifecycle.md) | Route before navigation and capture before teardown      |

## Load testing

| Standard                       | Decision                                                         |
| ------------------------------ | ---------------------------------------------------------------- |
| [Clients](load/clients.md)     | Use an instrumented client and validate before the sample closes |
| [Scenarios](load/scenarios.md) | Preserve identity from registration through repeated reads       |
| [Workload](load/workload.md)   | Translate user journeys into an observable workload              |
| [Metrics](load/metrics.md)     | Interpret request names, failures and achieved traffic           |

## Integrations

| Standard                         | Decision                                              |
| -------------------------------- | ----------------------------------------------------- |
| [Allure](integrations/allure.md) | Preserve meaningful phases and stable report identity |
| [CI](integrations/ci.md)         | Prove selection, execution and artifact ownership     |
