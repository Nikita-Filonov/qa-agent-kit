# How do you add a smoke tag to exactly one case?

`Join` adds the Orders feature to shared shop metadata. A case adds its smoke tag. The
following case checks the inherited regression tag independently.

[Example and test](runner_test.go) · [Full project][suite]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./runners
```

**Try it.** Move the smoke tag into the orders runner. The cancellation case now carries
the wrong selection metadata.

[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
