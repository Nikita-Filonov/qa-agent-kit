# Which operation must stop after a failed cart creation?

`Checkout.Buy` carries the returned cart ID into submission. The service double records
every submitted ID. The workflow wraps errors with the failing operation and preserves
their cause.

[Implementation](checkout.go) · [Test](checkout_test.go) · [Full project][accounts]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./workflows
```

**Try it.** Continue to submit after a creation timeout. The error and call history expose
the extra write.

[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
