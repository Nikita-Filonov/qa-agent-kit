# Go and Axiom standards

Start at [TestUsers](../../examples/go/projects/users/tests/users/suite_test.go). Follow a
[registered case](../../examples/go/projects/users/tests/users/rename_test.go) through
[suite tools](../../examples/go/projects/users/tests/users/suite_tools.go), the
[account fixture](../../examples/go/projects/users/fixtures/accounts.go) and the
[response checks](../../examples/go/projects/users/assertions/users.go). A rejected HTTP patch
should leave the original gRPC profile intact.

The [example module](../../examples/go/go.mod) targets Go 1.26 and pins Axiom v1.26.0,
testallure v0.49.0 and testlogger v0.40.0. In another project, run `go list -m all`
from its module root to check which versions and replacements apply.

- Run [small examples](../../examples/go/concepts/README.md) to isolate a library decision.
  The client example needs a loopback listener.
- Use [Users](../../examples/go/projects/users/README.md) to exercise both protocols against
  the running service.
- For test design independent of Axiom see [Base](../base/README.md). For other languages and
  maintenance see [all standards](../README.md).

## Frequent decisions

- A method never runs. Check [registration](concepts/suites.md#trace-a-missing-method) and
  [tool binding](concepts/toolsets.md#follow-the-value-from-binding-to-action).
- Two actors share a login. Trace
  [acquisitions](concepts/fixtures.md#count-acquisitions-before-reading-teardown) and
  [actor creation](concepts/factories.md#select-a-variant-or-create-another-actor).
- Setup leaves an account behind. Follow the
  [login failure](concepts/fixtures.md#follow-account-creation-through-a-login-failure) and
  [ownership transfer](concepts/fixtures.md#transfer-cleanup-exactly-once).
- A pool closes twice. Check the
  [first lookup and join mode](concepts/resources.md#join-before-opening).
- A successful PATCH is missing from the
  [next read](concepts/expectations.md#separate-acceptance-from-persistence). Trace the
  [attempts](concepts/retries.md#correlate-an-attempt-with-its-effects).
- Go fails with a green report. Compare the [attempt outcome](concepts/runtime.md) with
  [the last writable phase](integrations/allure.md#locate-the-last-writable-phase).

## Architecture

| Standard                                                     | Decision                                                   |
| ------------------------------------------------------------ | ---------------------------------------------------------- |
| [Project structure](architecture/project-structure.md)       | Trace a change from go.mod to a registered case            |
| [Package organization](architecture/package-organization.md) | Separate transport, typed clients and scenario composition |
| [File organization](architecture/file-organization.md)       | Keep registration, construction and scenarios easy to find |
| [Dependencies](architecture/dependencies.md)                 | Keep config resolution at the composition boundary         |

## Conventions

| Standard                                        | Decision                                                |
| ----------------------------------------------- | ------------------------------------------------------- |
| [Naming](conventions/naming.md)                 | Name capabilities and effects without redundant aliases |
| [Code style](conventions/code-style.md)         | Prefer explicit construction and small interfaces       |
| [Error handling](conventions/error-handling.md) | Preserve failure identity and cleanup diagnostics       |

## Concepts

| Standard                                   | Decision                                                              |
| ------------------------------------------ | --------------------------------------------------------------------- |
| [Runners](concepts/runners.md)             | Compose shared policy at the narrowest common boundary                |
| [Suites](concepts/suites.md)               | Check native discovery and explicit Axiom registration                |
| [Cases](concepts/cases.md)                 | Choose case inputs, identity and execution overrides                  |
| [Fixtures](concepts/fixtures.md)           | Survive a failed second acquisition without leaking the first         |
| [Configuration](concepts/configuration.md) | Trace an address, a timeout and a credential to their consumers       |
| [Resources](concepts/resources.md)         | Share pools without sharing an actor                                  |
| [Local values](concepts/local.md)          | Choose a typed slot, a fixture or an ordinary variable                |
| [Toolsets](concepts/toolsets.md)           | Keep private setup lazy and mandatory observation explicit            |
| [Factories](concepts/factories.md)         | Choose distinct fixtures, parameters or a factory                     |
| [Hooks](concepts/hooks.md)                 | Order reset, preparation, observation and teardown                    |
| [Contexts](concepts/contexts.md)           | Separate caller cancellation, observation and teardown                |
| [Clients](concepts/clients.md)             | Expose the operation contract without hiding refusals                 |
| [Builders](concepts/builders.md)           | Choose value semantics and a wire representation                      |
| [Test data](concepts/test-data.md)         | Keep a stable expected profile across operations                      |
| [Workflows](concepts/workflows.md)         | Forward returned identities and stop at the first failed prerequisite |
| [Assertions](concepts/assertions.md)       | Choose the active handle and preserve the reporter                    |
| [Expectations](concepts/expectations.md)   | Combine acquisition and domain comparison deliberately                |
| [Parallelism](concepts/parallelism.md)     | Protect parent resources and mutable state under scheduling           |
| [Retries](concepts/retries.md)             | Distinguish a case retry from observing the original operation        |
| [Steps](concepts/steps.md)                 | Name the operation and preserve the original failure                  |
| [Metadata](concepts/metadata.md)           | Keep business identity stable across inputs and attempts              |
| [Runtime](concepts/runtime.md)             | Choose a wrapper, a sink or a final outcome                           |
| [Plugins](concepts/plugins.md)             | Separate installation, attempt execution and terminal evidence        |

## Transport

| Standard                  | Decision                                                     |
| ------------------------- | ------------------------------------------------------------ |
| [HTTP](transport/http.md) | Keep status, body and execution error distinct               |
| [gRPC](transport/grpc.md) | Use generated service clients with bounded per-call contexts |

## Integrations

| Standard                         | Decision                                               |
| -------------------------------- | ------------------------------------------------------ |
| [Allure](integrations/allure.md) | Register the adapter once and preserve the test handle |
| [CI](integrations/ci.md)         | Choose which checks need a running service             |
