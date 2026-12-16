---
name: python-write-isolated-tests
description: "Write isolated Python tests with controlled external dependencies. Use for HTTP/gRPC mocks, Playwright route mocking or event-driven scenarios while preserving the real system under test."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Write isolated integration tests

Identify the system under test, its external dependencies and the behavior to observe.
Read existing mock administration, request context, fixture and assertion code. For Kafka
or eventual-state scenarios, read [event-driven checks](references/event-driven.md).
For a frontend with intercepted API requests, read [UI route mocking](references/ui-routes.md).

## Control dependencies explicitly

Keep the real application path under test. Replace external dependencies at the agreed
boundary through existing mock services or supported transport substitution. Do not patch
away the orchestration or business rule the test is intended to verify.

Build one coherent scenario across dependent services: identities, relationships, states
and error responses must agree. Use a scenario/correlation key if the project supports it.
Validate mock payloads against the dependency contract, not an invented shape.

Register rules before the action and restore state afterward, including failures. Check
how unmatched requests behave. Use per-test or per-worker namespaces/instances when rules
are mutable; a lock around a global reset does not isolate concurrent scenarios.

Preserve production/test layer separation. Do not import a production mapper into the
expected-result calculation and thereby duplicate its defect. Explain if an existing
shared contract is intentionally reused and which independent assertions remain.

## Verify the real behavior

Assert the application's result or side effect against scenario inputs. Where needed,
verify the outbound interaction as well. Test a controlled dependency failure and confirm
that the application's documented error behavior remains observable.

Run the isolated stack using the project's supported lifecycle. Report the real and mocked
boundaries, execution result and cleanup. Do not label a mocked integration test as E2E.
