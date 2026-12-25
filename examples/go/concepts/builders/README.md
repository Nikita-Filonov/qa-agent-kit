# Can a derived request change the original patch?

The value receiver returns a new patch with one changed field. Pointer fields distinguish
omission from explicit empty text or false. The test serializes the base and each variant
after building all of them.

[Implementation](patch.go) · [Test](patch_test.go) · [Full project][users]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./builders
```

**Try it.** Use `WithEnabled(true)` to build the disabled variant. The payload check
catches the wrong flag even though the JSON is valid.

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/builders/users.go
