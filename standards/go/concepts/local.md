# What belongs in cfg.Local?

A reporting helper built during setup may need the active attempt's test handle. Passing it
through a package variable makes the last test to bind it the owner of every subsequent
failure. In Axiom v1.26.0, `cfg.Local` gives the current config a typed place for a value that
already exists.

## Trace a real binding

[go/projects/users/tests/users/suite_tools.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go#L21-L25)

```go
var suiteToolset = axiom.NewToolset("users.tools", newSuiteTools)

func newSuiteTools(cfg *axiom.Config) suiteTools {
	return suiteTools{cfg: cfg, Builder: builders.Builder{}, Assert: assertions.New(cfg)}
}
```

The [runner hook][suite] calls
`suiteToolset.Bind`. The constructor creates the typed bundle for this config. The
[case][rename-test] gets the bound value
through `Action`. Neither the runner nor the suite receiver needs to keep a reference to the
current attempt's assertion adapter.

| Value                           | Owner                                   | Reason                                     |
| ------------------------------- | --------------------------------------- | ------------------------------------------ |
| Expected name for one update    | Local Go variable                       | Only the action needs it                   |
| Selected case variant           | [Case parameters][cases]                | The input is known when declaring the case |
| Attempt-bound assertion adapter | [Toolset][toolsets] or typed local slot | A hook creates it for a particular config  |
| Account requiring deletion      | [Fixture][fixtures]                     | Creation and release must stay paired      |
| Shared connection               | [Resource][resources]                   | Several attempts can borrow it             |

## Choose the missing-value policy

Use `axiom.NewLocalKey[T]` to name a slot. Name and type together identify it. A separately
created key with the same name and type sees the same value. Keep the declaration beside the
writer and readers to make accidental replacement visible.

- `SetLocal` stores a value. Replacing a value does not release anything held by the old one.
- `GetLocal` returns a value and a presence flag. A stored nil pointer can be present. Check
  the flag before interpreting the value.
- `MustLocal` panics when setup did not populate a required slot. Use it when the action
  cannot proceed without the binding. An after-hook collecting optional diagnostics should
  tolerate an earlier setup failure.

## Check that attempts stay independent

Bind a pointer in the first case. In the next case read the same key **before** its writer
runs. Expect absence. Repeat with a stored nil pointer and verify that lookup reports
presence. If the second action still sees a previous actor, inspect a captured pointer, suite
field or shared dependency inside the bundle. A fresh slot cannot undo mutation of a shared
object.

Keep writes on the owning execution path. Synchronize shared access across goroutines,
including any mutable objects stored inside. See the
[typed local API](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/local).

[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[cases]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/cases.md
[toolsets]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/toolsets.md
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/fixtures.md
[resources]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/resources.md
