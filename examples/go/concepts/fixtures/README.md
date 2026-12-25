# When does this test’s file disappear?

A typed fixture creates an upload on first access. Two calls to `Get(cfg)` return the same
path. Cleanup removes that path before the next case. The parent checks the file system
after each case.

[Example and test](fixture_test.go) · [Full project][accounts]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./fixtures
```

**Try it.** Move the final absence check into the case. The file is still live there.

[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
