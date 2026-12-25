# Which Go package should own a new capability?

An import path should explain why the caller needs this package. Keep infrastructure reusable
across domains while making protocol-specific types visible where callers need them.

| Requirement in Users                             | Owner                            |
| ------------------------------------------------ | -------------------------------- |
| Add a field to the PATCH contract                | [models][users]                  |
| Populate an explicit empty name                  | [builders][builders-users]       |
| Send JSON and close the response body            | [transport][http]                |
| Interpret the profile status and payload         | [httpclients][httpclients-users] |
| Call the generated authentication service        | [grpcclients][authentication]    |
| Resolve credentials and compose a private client | [fixtures][clients]              |
| Select which state changes are allowed           | [tests/users][rename-test]       |

A generated RPC type already defines its wire shape. A second local type is useful when it
represents a different contract or a transport-independent expected state. Avoid wrapping a
generated type simply to give the test package a shorter import.

## Add payment authorization

For the [second suite][project-structure], keep the first authorization
request in `models/payments.go` and the endpoint in `clients/httpclients/payments.go`. It can
reuse the HTTP transport if connection policy and timeouts agree. Pass the payment URL and the
attempt's token when constructing the client. A Users client with a rewritten base URL would
still expose the wrong operations.

The first check can compare a known amount, currency and user ID with the receipt. A second
check might read the profile over gRPC to verify that the account email remained unchanged.
Give that coordination to the scenario. The payment package should compile without importing
the Users suite.

If payment types and helpers begin to share private validation rules or collide with other
package names, a focused `payments` package gives them an explicit boundary. Check its imports
with `go list -f '{{.ImportPath}} {{.Imports}}' ./projects/users/clients/...` from the
[module root][go]. An import of `tests/users` from a client is a
dependency in the wrong direction.

## Check the import graph

Use `go list -deps -test` for the affected package. Check what a new import would pull into a
pure mapping test. A transport should compile without the service’s validation schema. A
client should not import fixtures to find its caller.

An operation-specific file is cheaper than a new exported package when only one suite uses the
capability. See [file organization][file-organization] and
[dependency direction][dependencies].

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/models/users.go
[builders-users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/builders/users.go
[http]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/transport/http.go
[httpclients-users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/httpclients/users.go
[authentication]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/grpcclients/authentication.go
[clients]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/clients.go
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/project-structure.md#add-a-second-suite
[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
[file-organization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/file-organization.md
[dependencies]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/dependencies.md
