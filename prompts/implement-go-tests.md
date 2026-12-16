# Implement Go tests with Axiom

Use `go-write-api-tests` for HTTP, `go-write-grpc-tests` for gRPC, or
`go-write-isolated-tests` for controlled external dependencies.

Implement [scenario] against [public contract]. Inspect the selected Axiom version and
reuse this project's runner, fixtures, toolset, clients and expectations. Keep setup,
action and verification explicit, register the case and run it uncached. Report the
command, result and unavailable prerequisites. Use synthetic data in any reusable example.
