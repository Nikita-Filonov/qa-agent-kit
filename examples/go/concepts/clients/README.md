# What crosses the client boundary?

The [Users client][users] talks to a local
`httptest` route. An explicit empty name reaches the handler. HTTP 422 carries a typed
validation error and the transport error stays nil. If the server ends the body early,
the client returns both the known status and the read error.

The [gRPC example](grpc_test.go) starts with a caller that already has credentials.
The actor must supply exactly one authorization value for its call, preserve the trace ID
and leave the caller's metadata intact. This check needs no server.

[Example and test](users_test.go) · [Full project][users]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./clients
```

**Try it.** Omit the empty field. The handler returns 400 instead of the contracted
validation response.

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/httpclients/users.go
