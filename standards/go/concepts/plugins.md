# When does plugin code actually execute?

Axiom v1.26.0 installs plugins during planning as well as on attempts. Treat installation as
registration of behavior. Creating accounts, opening report entries or starting timers
directly in installation can produce work for an attempt that never runs.

[go/projects/users/tests/runner.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go#L11-L15)

```go
var Runner = axiom.NewRunner(
	axiom.WithRunnerMeta(axiom.WithMetaTags("api", "regression"), axiom.WithMetaEpic("Profiles")),
	axiom.WithRunnerPlugins(testallure.Plugin(), testlogger.Plugin()),
	axiom.WithRunnerResources(resources.Config, resources.GRPC, resources.HTTP),
)
```

## Choose where to register behavior

| Need                                       | Owner                                                   |
| ------------------------------------------ | ------------------------------------------------------- |
| Set up data for one case                   | Fixture or explicit [hook][hooks]                       |
| Attach diagnostics to a business operation | Named step or client reporter                           |
| Observe lifecycle across a suite           | Plugin with callbacks or wrappers at the relevant phase |
| Hold a shared connection                   | Runner resource                                         |

Runner plugins install before case plugins. Confirm how callbacks compose for the selected
version, especially when a plugin decorates the test handle. A registration function can run
with an attempt number of zero during planning. Start per-attempt activity at execution entry.

## Count registrations separately from actions

Installing the same reporter on a shared runner and again at case level can attach two
callbacks to one attempt. For a duplicate log entry, first count the request with a recording
transport. Then count step entries and sink deliveries. One request, one step and two log
deliveries suggest duplicate registration. Two requests under one step point toward repeated
work inside the step or a wrapper.

When a plugin needs the final outcome, use the [attempt sink][runtime]. Closing a result at
the end of the action excludes after-hooks and fixture cleanup. Starting activity during
planning also makes exclusions look like incomplete cases.

## Verify across exits

Compare a failure during authentication with a failure while checking an update. Only the
second run should contain the update step. Both should reach the
[attempt observer][runtime] if they started. Match callbacks by run ID and attempt number
before counting duplicates.

Use
[Axiom plugin documentation](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/plugins)
and the selected plugin module versions in [go.mod][go]. A core
version alone does not identify the reporting adapter.

[hooks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/hooks.md
[runtime]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/runtime.md
[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
