---
rules:
  - Set deadlines on external calls. Give cleanup a fresh context if the test context can expire.
---

# Which timeout cancels which operation?

An HTTP write, a gRPC read and a cleanup RPC can have different deadlines even in one test.
Identify the parent of each operation explicitly. Do not infer shared cancellation from
adjacent calls.

[go/projects/users/transport/grpc.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/transport/grpc.go#L15-L25)

```go
func (c GRPC) Context(ctx context.Context) (context.Context, context.CancelFunc) {
	if c.Token != "" {
		headers, ok := metadata.FromOutgoingContext(ctx)
		if !ok {
			headers = metadata.MD{}
		}
		headers.Set("authorization", "Bearer "+c.Token)
		ctx = metadata.NewOutgoingContext(ctx, headers)
	}
	return context.WithTimeout(ctx, c.Timeout)
}
```

The [Users client][users] defers
the cancellation function for every RPC. A shorter caller deadline still wins. The case passes
`cfg.Context.Raw` to HTTP and `cfg.Context.RPC` to gRPC. The [metadata test][metadata-test]
starts with another actor's token. The client sets one authorization value on the child
context and preserves the trace ID and the original caller. If an interceptor owns
authorization in your project, leave it as the only writer.

## Check the effective channels

Axiom normalizes missing runner channels from Raw. A case overriding only Raw may still retain
the runner’s RPC, DB and MQ contexts. Joined runners can also carry already-normalized values.
Override the channels that must share cancellation explicitly. Check
[Axiom contexts](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/context) for the
project’s version.

To check propagation without a network call, start with two independently cancellable
contexts. Supply one as the runner RPC context and the other as the case Raw context. Cancel
the second and check `cfg.Context.Raw.Err()` and `cfg.Context.RPC.Err()` separately. The RPC
context should remain active until its own cancellation. Repeat with an explicit RPC override
to exercise shared cancellation.

For polling, derive a short-lived child for one read and cancel it before the next iteration.
Do not cancel the overall observation on a single completed read. Respect the outer deadline
and identify which timeout actually fired.

## Test teardown independently

Cancel the caller before a read and confirm the operation terminates. The
[account cleanup][accounts] starts with an
independent context and applies the configured timeout to each RPC. A multi-call cleanup may
also require a total budget. Avoid replacing the normal test context with a background context
just to hide cancellations. See [Go context](https://pkg.go.dev/context).

[metadata-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/clients/grpc_test.go
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/grpcclients/users.go
[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
