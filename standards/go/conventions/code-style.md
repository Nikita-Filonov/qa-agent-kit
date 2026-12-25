---
rules:
  - Use named constructors for fixture graphs and toolsets. Keep error checks next to the call.
---

# Keep Go setup and cases easy to scan

Use named constructors for fixture graphs and toolsets that reviewers will search for. A short
case action can remain a closure because its inputs and expected result are local to that
case. Break a constructor into helpers when it has multiple failure or ownership boundaries.

[go/projects/users/tests/users/suite_tools.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go#L23-L25)

```go
func newSuiteTools(cfg *axiom.Config) suiteTools {
	return suiteTools{cfg: cfg, Builder: builders.Builder{}, Assert: assertions.New(cfg)}
}
```

This constructor binds cheap capabilities. There is no registration request hidden in the
struct literal. Another constructor that acquires an external resource should make its error
and cleanup paths just as easy to find.

## Choose the receiver and the interface

A value receiver works for the
[patch builder][patch] because each operation
assigns a new pointer field on a copy. A copied struct containing a map or slice can still
share mutable storage. Inspect members before assuming a value receiver preserves isolation.

Define a narrow interface at an actual consumer, as in
[checkout][checkout]. A wide interface mirroring
every generated RPC raises the cost of a focused double. A concrete client is fine when no
substitution or smaller dependency is needed.

Use `gofmt`, then review grouping by responsibility. Keep error checks adjacent to their
calls. A long chain that obscures the request deserves a named input. A variable introduced
solely to shorten `tools` usually does not.

[patch]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/builders/patch.go
[checkout]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/workflows/checkout.go
