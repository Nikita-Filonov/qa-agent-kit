# Find the Go module and the suite that runs

Identify the module that builds the selected test package. Check `go env GOMOD GOWORK`, the
active workspace, replacements, vendor mode and build tags. Read the effective modules before
copying an API call. A workspace may select a different implementation from the version
visible in one file.

## Follow Users

1. The [module][go] selects Go 1.26, Axiom v1.26.0 and separately
   versioned plugins. The server package supplies the generated protobuf types.
2. The [shared runner][runner] owns shared
   configuration, resources and reporting. The
   [domain runner][suite] adds the Users
   fixtures and binds the toolset.
3. [TestUsers][suite-test] registers two
   methods. Each method runs an
   [explicit case][rename-test] and
   accesses its dependencies through the
   [toolset][suite-tools].
4. The HTTP call and gRPC read have distinct clients. One set of profile expectations connects
   both.

## Add a second suite

Suppose a new Payments API authorizes an amount for a registered user. It shares
authentication with Users. It has its own base URL and can be unavailable on a developer's
machine. The following paths describe a proposed extension.

1. Add `tests/payments` in the existing module. Register a native `TestPayments` entry and one
   authorization case. Keep the payment client and endpoint configuration in the
   [packages that own them][package-organization].
2. Compose a sibling of the Users runner from the shared definitions. Check inherited
   metadata. The current epic is `Profiles`. Move that label to Users if it no longer
   describes both suites.
3. Register required account and token fixtures on the Payments runner. Bind a small payment
   toolset. Resolving a user should not construct every private client the Users suite happens
   to expose.
4. Run Users alone with no payment address. Its configuration, selected cases and report
   labels should remain unchanged. A selected payment case must diagnose its missing address
   before sending a request.

Two test packages normally run in different test binaries. A common runner definition cannot
make a single in-memory pool or account span them. Count setup costs per package when choosing
[parallelism][parallelism].

## Extend the right root

Use Axiom for a new automation suite following this model. Plain `testing` remains a good fit
for small builder and adapter checks. A new gRPC client does not by itself require a second
module or a second suite. Split when ownership, dependencies or runtime prerequisites
genuinely differ.

Run the [small examples][concepts-guide] first. Then start the
[Users server][users-guide] and check which cases appear
in the output of `go test -count=1 -v ./projects/users/tests/...`. See
[Go modules](https://go.dev/ref/mod) and [suite discovery][suites].

[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
[runner]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go
[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[suite-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_test.go
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[suite-tools]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go
[package-organization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/package-organization.md#add-payment-authorization
[parallelism]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/parallelism.md
[concepts-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/README.md
[users-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/README.md
[suites]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/suites.md
