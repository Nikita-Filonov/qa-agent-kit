---
name: go-write-isolated-tests
description: "Test Go components or services with controlled downstream calls. Use Axiom fixtures, local HTTP servers or recording doubles to verify effects, failures and asynchronous work."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Isolate a dependency in a Go test

Identify the public action, real decision and dependency to replace. Follow existing
Axiom or native Go test wiring. Keep a service-level case at its requested boundary.
A direct workflow test and an HTTP call to a running service support different claims.

## Pick the smallest useful double

- To verify encoding or response decoding, keep the real client. The
  [local HTTP example](examples/go/concepts/clients/users_test.go) checks an explicit
  empty field at the server and returns the corresponding protocol result.
- To verify orchestration, inject a recording dependency. In
  [Checkout](examples/go/concepts/workflows/checkout_test.go) a creation timeout must
  preserve its cause and leave the submission history empty. Compare the success path
  to make sure the recorder can observe a submission.
- For a process boundary, configure the real service to use a test-owned dependency.
  Scope responses and call history by case. Make unmatched calls observable and keep
  identities consistent across services.

## Control setup and observation

Install recording rules after any reset. Check the actual [hook order](standards/go/concepts/hooks.md).
Registration alone does not resolve a lazy fixture. For events, activate the observer,
confirm readiness and then trigger the write once. Match the business key and bound the
whole read loop. Report the last relevant observation on timeout.

Use [workflow checks](standards/go/concepts/workflows.md) to separate observations from
the expected result. Assert exact call counts only where guaranteed. Keep shared resets
serial unless the cases have [independent state](standards/go/concepts/parallelism.md).

Run the selected cases uncached. Wait for workers to finish before reading the final
call history. Check cancellation and cleanup on failure. State which dependencies were simulated
and which calls actually occurred.
