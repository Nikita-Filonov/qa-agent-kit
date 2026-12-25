# What can outlive the call to RunCase?

A parallel subtest may begin its action after `RunCase` returns. A parent function’s deferred
close can run before its parallel children resume. Put shared release on the owning test’s
cleanup stack or in a runner resource with an appropriate lifetime.

## Locate the switch that actually schedules work

| Scope                                   | Control                                                                      | What remains shared                                             |
| --------------------------------------- | ---------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Package test binaries                   | `go test -p 1` limits concurrent package work for this command               | Other jobs and separately launched processes                    |
| Native parallel tests inside one binary | `-parallel 2` provides up to two slots to tests that opt in                  | Any global clients, credentials and server state                |
| Axiom suite methods                     | `WithSuiteConfigParallel()` or `WithSuiteTestParallel()` on one registration | Runner resources and any state captured by the receiver factory |
| Axiom case                              | `WithRunnerParallel(axiom.WithParallelEnabled())` or `WithCaseParallel(...)` | The surrounding method and unrelated packages can still overlap |

Disabling parallelism for one case does not reserve a database for its containing method. A
suite that resets a single shared mock needs its own instance or exclusive access through the
final observation and cleanup. Check the [Go command flags](https://pkg.go.dev/cmd/go)
alongside
[Axiom scheduling](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/parallel).

## Prove overlap without guessing a sleep duration

Use two named cases under one parent test and enable case parallelism on their runner. Make
each action announce its actor in a synchronized set. When both distinct actors have arrived,
close a shared channel exactly once. Each action waits on the channel with a bounded timeout
before it can leave.

1. Register both cases and let the parent function return. Waiting in the parent for a
   parallel child can prevent that child from resuming.
2. Select the **whole parent** with at least two parallel slots. Each action should see both
   names before either returns.
3. Repeat the probe with one slot. The first participant must time out. A pass here suggests
   the probe is measuring consecutive visits.
4. Once overlap is proven, check actor-specific results and cleanup. The barrier establishes
   overlap only. It cannot establish isolation.

Keep this as a focused scheduling probe. A regular case that requires an unrelated sibling to
be selected can no longer run independently.

## Verify with two actors

Start two cases updating the same field on distinct accounts. Check target IDs in both HTTP
and RPC results. Let one cleanup run before the other read. Two independent HTTP clients can
update the same remote account using perfectly synchronized Go code. Both writes may return
200. The final read then reveals a different actor’s value or a 404 from its cleanup.

From the [example module][go] run
`go test -race -shuffle=on -count=3 ./concepts/...` on a supported host. This exercises the
local packages under the selected scheduler. The bundled concept cases do not enable case
parallelism. This command checks for races on exercised paths and varies test order. It cannot
substitute for the two-participant probe. See [Go subtests](https://pkg.go.dev/testing).

[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
