# Did the test actually read the profile after the write?

A `ProfileReader` supplies the current profile using the Axiom RPC context. The
expectation delegates comparison to [profile assertions](../assertions/profile.go). The
test counts reads independently of the expected data.

[Implementation](profile.go) · [Test](profile_test.go) · [Full project][rename-test]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./expectations
```

**Try it.** Return a stale first name from the reader. The identity still matches, but the
name check must fail.

[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
