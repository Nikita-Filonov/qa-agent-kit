# Which settings can a runner share?

An HTTP update returns the intended profile. A gRPC read immediately returns an unknown user.
Both services are healthy. Before adding a retry, check whether the two clients reached the
same environment.

## Trace the selected values

The [Users settings resource][transport]
reads two environment variables and supplies a common call timeout.

[go/projects/users/resources/transport.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/resources/transport.go#L19-L32)

```go
var Config = axiom.DefineResource("config", func(*axiom.Runner) (Settings, func(), error) {
	return Settings{
		HTTPURL:     env("USERS_HTTP_URL", "http://127.0.0.1:8200/api/v1"),
		GRPCAddress: env("USERS_GRPC_ADDRESS", "127.0.0.1:9200"),
		Timeout:     3 * time.Second,
	}, nil, nil
})

func env(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
```

| Value                | First consumer                           | Scope and failure to check                                                        |
| -------------------- | ---------------------------------------- | --------------------------------------------------------------------------------- |
| `USERS_HTTP_URL`     | [HTTP fixture][clients]                  | Check the API prefix once. A second prefix can turn every call into a router 404  |
| `USERS_GRPC_ADDRESS` | [Connection resource][transport]         | Check the service target. Constructing a channel alone cannot establish readiness |
| `Timeout`            | HTTP client and [RPC call context][grpc] | Seconds are explicit in the settings. A shorter parent deadline still wins        |
| Access token         | Attempt-specific clients                 | Two actors must never change each other's shared settings                         |

The example treats empty values as absent and falls back to a local server. A job that
requires an explicitly selected target should reject missing or malformed configuration before
it creates an account. Check the URL scheme, host, API prefix and permitted environment
together. A syntactically valid endpoint can still belong to the wrong environment.

## Choose when configuration becomes fixed

The runner registers the definition. The first successful lookup stores its result. Changing
an environment variable after a private client has been constructed cannot retarget the open
pool or the cached settings. Changing both addresses in the middle of a case can also send
cleanup to a different server.

For two environments in one process, construct independent settings and resources at their
composition roots. If composing runners, inspect
[whether an existing value is inherited][resources]. Prefer passing a
settings value directly into a focused client test. Process-wide environment overrides make
parallel configuration cases interfere with each other.

## Check a bad target without a live write

1. Resolve the settings on a fresh runner. Inspect the effective addresses using safe,
   credential-free diagnostics.
2. For a loader that validates configuration, supply a malformed URL and count connection
   attempts. Expect a configuration error and zero attempts. The simple Users loader only
   supplies defaults.
3. For the transport path use the
   [loopback client exercise][clients-guide]. Give it a
   valid server and an incorrect prefix. Check that the route mismatch cannot satisfy a domain
   rejection.
4. Restore the expected prefix and confirm the request reaches the intended method. Test
   service readiness separately before the first live mutation.

See [Axiom resources](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/resource) for
construction and failure caching.

[transport]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/resources/transport.go
[clients]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/clients.go
[grpc]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/transport/grpc.go
[resources]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/resources.md#join-before-opening
[clients-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/clients/README.md
