# How long do two cases share a store?

Both cases obtain the same directory through `Get(cfg.Runner)`. A nested Go test owns the
runner. The parent verifies cleanup after that boundary returns.

[Example and test](store_test.go) · [Full project][transport]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./resources
```

**Try it.** Move the final absence check immediately after the first case. The second case
still needs the directory.

[transport]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/resources/transport.go
