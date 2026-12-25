# Which layer owns the channel, call and token?

A channel can serve several generated stubs. A login result belongs to a particular actor. Put
the connection under a [resource][transport]
and inject the appropriate call settings into each typed service client.

[go/projects/users/fixtures/clients.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/clients.go#L20-L25)

```go
func authenticationClient(cfg *axiom.Config) grpcclients.AuthenticationClient {
	return grpcclients.AuthenticationClient{
		Service:   v1.NewAuthenticationServiceClient(resources.GRPC.Get(cfg.Runner)),
		Transport: transport.GRPC{Timeout: resources.Config.Get(cfg.Runner).Timeout},
	}
}
```

## Separate service contracts

[Authentication][authentication]
returns the full login response.
[Users][users] exposes creation,
read and deletion. A fixture can treat an empty token as failed setup. A direct contract test
needs to inspect that exact response. Keep success-only extraction above the service boundary.

Pass the caller context first. Derive a bounded child per operation and release it immediately
after the call. Check for existing authorization on the parent. The Users client replaces
it on the child context when given an actor token. Without a token, the child inherits
parent metadata. Start unauthenticated tests with a caller free of credentials.
The example uses an insecure channel for a server on loopback. For a remote service, use
its configured transport credentials.

## Preserve evidence

A gRPC error can contain service status and details. Compare the documented status,
distinguish a deadline from an application refusal and preserve structured details where
required. Successful transport completion still requires checking submessage presence. A
generated getter returning an empty string cannot prove the submessage existed.

Use two responses from a local test double. An unauthenticated call should expose the RPC
status. A successful call with a missing user should fail the response check before any field
comparison. Both paths must leave the connection available until the runner releases it. See
[metadata](https://pkg.go.dev/google.golang.org/grpc/metadata),
[deadlines](https://grpc.io/docs/guides/deadlines/) and
[effective contexts][contexts].

[transport]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/resources/transport.go
[authentication]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/grpcclients/authentication.go
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/grpcclients/users.go
[contexts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/contexts.md
