# What survives another Axiom attempt?

Inspect the effective retry policy and the service’s write semantics before adding attempts.
Axiom v1.26.0 defaults to one attempt. `WithRetryTimes(2)` permits two attempts in total.
`WithCaseRetry` can override the runner delay and limit independently. Read `cfg.Retry` for
the effective settings. A retry executes another attempt of the case. A read loop should
instead observe the original entity within a deadline.

## Trace the state across attempts

| State                          | What to expect                                                 |
| ------------------------------ | -------------------------------------------------------------- |
| Successfully resolved fixture  | Fresh attempt cache. Repeated setup can create another account |
| Runner resource                | Same runner lifetime, including normally cached setup failures |
| Parameter containing a pointer | Referenced data can still be shared. Recreate mutable inputs   |
| Database change                | Remains until explicitly removed or compensated                |
| Failed Go subtest              | Earlier failure persists even if a subsequent attempt passes   |

A first write can succeed before a delayed read fails. Repeating the entire case against a new
identity may now succeed while leaving the first attempt unresolved. Reusing the same identity
may create a duplicate. Look up the first write by its business key before deciding whether
the contract permits another write.

## Correlate an attempt with its effects

Record `cfg.Attempt.RunID` with `cfg.Attempt.Number`. Axiom keeps the run ID and increments
the attempt number from one. A new config receives its own fixture cache. Setup hooks and
plugin installation can execute again. A cleanup failure can also affect the retry decision,
even if the action itself passed.

On a repeated write, retain the application identity separately. An attempt number
distinguishes executions in the runner. It cannot tell you whether the service received one or
two business operations. A replay test deliberately submits the same order ID twice in one
attempt. Retrying the case can generate a new ID and produce a second pair of submissions.

With Axiom parallel scheduling and multiple attempts, the case container can run in parallel
with other cases. Its own attempts run in sequence. Let the framework schedule the container.
Manually suspending an individual attempt through `t.Parallel` can change when the runner sees
a completed result.

## Inspect both attempts

In a local probe with two attempts, fail the first after acquiring the
[Users account][accounts]. Have the second
pass. Expect one run ID, two different account IDs and two releases. The first account should
be gone before the next acquisition. The native Go test still fails. Compare with a CI retry
that starts a separate process and may retain only its last exit code. See
[result accounting][reporting].

Consult [Axiom retries](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/retry) and
[resource setup policy](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/resource).

[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/reporting.md
