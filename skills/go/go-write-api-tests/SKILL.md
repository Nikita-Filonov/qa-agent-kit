---
name: go-write-api-tests
description: "Write Go HTTP API tests with Axiom or the existing Go test harness. Cover request encoding, typed responses, rejected mutations and persisted state."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Test an HTTP operation in Go

Trace a neighboring case through the runner, typed client and assertions. Check the
endpoint contract, module versions, authentication scope and data owner. Use Axiom for
new test infrastructure. Keep the target's existing transport and runner for a new case.

## Preserve the wire contract

Follow the [PATCH client](examples/go/projects/users/clients/httpclients/users.go).
Build the path and request once. Pass the current context and timeout. Preserve transport
errors, status, contractual headers and the correct body branch. A valid 422 response
can be the expected result. A truncated 422 still has a status, but the body read failed.
Check the error before using the payload. See [HTTP handling](standards/go/transport/http.md).

For PATCH, compare the [builder](standards/go/concepts/builders.md) with the
[local HTTP check](examples/go/concepts/clients/users_test.go). An omitted first name
and an explicit empty string exercise different server decisions. Confirm the serialized
payload before diagnosing a validation failure. When JSON field names are contractual,
check exact keys on the wire. A typed decoder can accept a change in capitalization.

## Check the mutation

Prepare test-owned data. For Axiom, bind the toolset before use and register
the case in the [suite](standards/go/concepts/suites.md). Use the
[registration exercise](examples/go/concepts/suites/README.md) to check how the runner
selects a case. Keep the scenario inputs visible.
A second lookup of the same fixture returns the same account within an attempt.

Follow the [rename cases](examples/go/projects/users/tests/users/rename_test.go).
Check the transport error first, then status and the intended payload through
[domain assertions](standards/go/concepts/assertions.md). Read back the original identity
after rejection. Where the contract permits, first save a value different from the initial
one and verify it. Compare protected fields with that snapshot to catch accidental resets.
For deletion, verify disappearance using the contract's specified observation.

Format and vet the affected packages. Run the selected cases uncached against a ready
service. Confirm their names in the output and check cleanup after failure.
