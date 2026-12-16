---
name: go-write-isolated-tests
description: "Write black-box Go isolation tests with Axiom, real service processes and controlled dependencies, including asynchronous observable outcomes."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Write isolated Go tests with Axiom

Identify the real system under test, public entry point and controlled dependencies. Read
its Axiom version, environment lifecycle, runner hierarchy, reset hooks, fixture definitions
and closest passing scenario. Keep component, isolated integration and live cross-service
checks distinct; do not substitute one boundary without a requested scope change.

## Prepare coherent state

Keep the actual service path real and replace only the agreed external dependencies. Use
existing mock/control clients and supported local infrastructure. Do not copy private
service contracts, test IDs, hostnames, account data or business rules into reusable examples.
Read [asynchronous observation](references/async-observation.md) for workers and event streams.

Scenario data expresses intent; pure builders produce requests or mock interactions.
Workflows perform preparation and return typed results. Axiom fixtures wire dependencies
and own cleanup. Keep initialization failures from leaking partially acquired resources.

Registering a fixture does not run it. Use the installed explicit activation mechanism for
required preparation, after reset and before action. A parameterized fixture selects one
cached value per attempt; use a factory for several fresh objects. Keep mutable scenario
state out of runner resources and global caches.

Choose concurrency from state ownership. A shared resettable database or mock simulation
requires serialization or separate instances/namespaces; a reset lock alone is insufficient.
When independent mocks append rules, confirm reset and duplicate-match semantics instead
of allowing one fixture to replace another fixture's configuration.

## Observe the contract

Trigger the operation once through a typed client or reusable workflow. Verify transport
outcome, then the required public result and relevant side effects. Expectations receive
scenario inputs and observations; they must not derive the expected result from the actual
response or reuse production mapping logic. Use real assertions, not only `cfg.Assert` events.

Run the local environment's supported lifecycle and focused suite with cache disabled.
Confirm setup, observation and cleanup after failures. Record the real/mocked boundaries,
commands and any unavailable infrastructure; a compiled suite is not an executed scenario.
