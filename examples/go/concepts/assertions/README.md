# Where should the status and profile be checked?

An Axiom step groups the checks. The domain assertion first checks the transport error and
status, then compares the returned profile. The caller supplies the expected identity.

[Implementation](profile.go) · [Test](profile_test.go) · [Full project][users]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./assertions
```

**Try it.** Change the response ID to 99. A status-only check would still pass. Inspect
the profile diff.

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go
