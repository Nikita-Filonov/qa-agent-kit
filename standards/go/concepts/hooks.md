# When must a dependency already be active?

Use a hook when the lifecycle position matters to all participating cases. A hook that
silently creates a default account for every case makes a public operation depend on
authentication. Prefer an optional fixture for that account.

## Put the action on a timeline

| Phase                          | Suitable work                                 | Failure to watch                                         |
| ------------------------------ | --------------------------------------------- | -------------------------------------------------------- |
| Before all                     | Runner-wide readiness                         | Resetting state needed by another runner                 |
| Before test                    | Bind tools, perform required attempt setup    | Eager binding opens a session before reset               |
| Action                         | Invoke the selected operation                 | A helper repeats a write                                 |
| After test                     | Capture evidence while attempt fixtures exist | A new lookup starts a service solely to report a failure |
| Fixture cleanup                | Remove per-attempt records                    | Cleanup needs an already closed client                   |
| After all and resource cleanup | Final diagnostics, then shared release        | An untracked background worker still holds a connection  |

In Axiom v1.26.0 runner hooks precede case hooks within each phase.
[Users][suite] binds tools in a runner
hook. If a case resets its environment later, earlier bindings must not retain invalidated
clients. An observer required before publication must also be active before the action
regardless of which hook binds the handle.

## Prove failure ordering

Have a before-test hook resolve a fixture with a release counter, then fail setup. Expect zero
action calls, one release and a setup error. If the factory itself fails before it hands off
the callback, the factory must release any partially acquired state. See
[Axiom hooks](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/hooks) and
[fixture cleanup][fixtures].

[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/fixtures.md
