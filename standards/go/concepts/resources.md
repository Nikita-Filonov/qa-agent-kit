---
rules:
  - Share runner resources only when they remain safe across cases and retries.
---

# What is safe to share between attempts?

A runner resource suits a dependency whose successful value remains valid across its cases and
retries. A registration at runner scope does not make a fixture shared. Check which definition
type and lookup are used.

[go/projects/users/resources/transport.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/resources/transport.go#L34-L37)

```go
var HTTP = axiom.DefineResource("http", func(r *axiom.Runner) (*http.Client, func(), error) {
	client := &http.Client{Timeout: Config.Get(r).Timeout, Transport: &http.Transport{}}
	return client, client.CloseIdleConnections, nil
})
```

This pool has a bounded client timeout and owns idle connection cleanup. An
[HTTP users fixture][clients] borrows the pool
and combines it with one account token. If a shared client also mutates a cookie jar, confirm
that two actors cannot overwrite each other’s state. Concurrency safety of the container does
not establish business isolation.

## Who releases what?

The runner releases resources after its after-all hooks, in reverse acquisition order by
default. If opening a session requires a pool, resolve the pool before constructing the
session so the session closes first. Attempt cleanup can still use those dependencies. A
caller that closes a borrowed connection in its own defer can break the next case. An
independently opened response body still needs an owner for each request.

Axiom v1.26.0 normally caches a failed resource construction for that runner. A case retry
does not automatically repair a failed shared initialization. If a specific dependency can
safely reopen after a transient error, its definition can opt into
[retry on the next lookup](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/resource#constructor-errors)
with `axiom.WithResourceSetup(axiom.WithSetupFailure(axiom.SetupFailureModeRetry))`. The
current caller still gets the failure. Use `TryGet` to inspect that error. A required `Get`
panics on failure. Both use the same cache.

## Join before opening

[Users][suite] joins two runners when it
declares the suite. The [shared runner][runner]
contains resource definitions. It has not opened the HTTP pool or gRPC channel. The composed
runner can resolve the clients later and own their release.

Move that first lookup before `Join` and the same composition can copy ownership of an already
open handle. In v1.26.0,
[resource join policy](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/resource#join-semantics)
controls cached values and cleanup. The definition and its cached value are merged separately.

Suppose the base has opened a client against endpoint A. The overlay registers a new
constructor for endpoint B under the same name but has no cached client. With inheritance the
joined registry can hold B's definition and A's cached client. Check the endpoint reached by a
request. Inspecting only the winning definition misses this error.

Assume the source runner already resolved one resource with a cleanup callback. Join it with
an otherwise empty runner, resolve the same key on the joined runner, and finish both once.

| Mode                        | What the joined lookup receives                       | Constructor calls in total | Cleanup calls in total |
| --------------------------- | ----------------------------------------------------- | -------------------------- | ---------------------- |
| `JoinModeInherit` (default) | Same cached handle and a copy of its cleanup          | 1                          | 2                      |
| `JoinModeFresh`             | An independently constructed value                    | 2                          | 2                      |
| `JoinModeBorrow`            | The original value while the source remains its owner | 1                          | 1                      |

A borrowed pool must outlive all its borrowers. A fresh registry is appropriate when each
runner should own its own construction. With inheritance, the original and copied cleanup can
both run against one physical handle. `Runner.Copy()` also copies registered cleanup
callbacks. Selecting a fresh join mode does not change copy semantics.

## Reproduce the ownership error safely

Use a constructor that increments an open counter and returns a number. Give it a cleanup that
only increments a second counter. Run two sequential cases under one nested Go test. Have the
first resolve the resource on the source runner. Join after it returns and have the second
resolve the same key through the composed runner. Register the source owner's lifecycle first
so that the joined runner finishes before it. Check counts **outside** the nested test after
its cleanup. This detects repeated release without closing a live channel twice.

Run a second control with the join before the first lookup and use only the composed runner.
Expect one open and one release. If both runners open independently after the join, two opens
can be correct. The opening order is part of the test.

## Handle a failed first acquisition

Suppose opening a socket succeeds but a readiness check fails. Release the socket locally
before returning the error. The runner cannot own a callback that was never registered. A
second lookup on the same runner normally sees the cached error. Count constructor calls to
tell a cached failure from a new failed connection. Use a fresh runner to prove that corrected
settings can initialize the service. A joined runner can try construction again because the
original setup error stays with its owner.

Avoid opening unrelated resources from a startup hook that can still fail. In
[runner startup](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/runner) automatic
finish registration follows startup. If an early hook panics, a later finish hook is a poor
fallback for a partially opened connection.

## Prove the lifetime

The [store exercise][resources-guide] uses a nested test as
a lifecycle boundary. Two cases see the same directory. The parent checks absence only after
the nested test and its cleanup return. Compare the
[per-attempt file][fixtures-guide]. See
[Axiom resources](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/resource).

[clients]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/clients.go
[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[runner]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go
[resources-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/resources/README.md
[fixtures-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/fixtures/README.md
