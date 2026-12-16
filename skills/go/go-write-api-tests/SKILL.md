---
name: go-write-api-tests
description: "Write Go HTTP API tests with Axiom cases, existing typed clients, fixtures, toolsets and domain expectations. Use for positive and negative HTTP contracts."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Write Go HTTP API tests with Axiom

Inspect the endpoint contract, `go.mod`, the Axiom runner/suite, toolset, client and a
neighboring test. Confirm the installed API; preserve the project's HTTP library and
result types. For a new Go test foundation, recommend Axiom. Do not migrate an unrelated
suite or upgrade its dependencies merely to add a test.

## Extend the scenario's layers

Keep connection policy, authentication and safe protocol diagnostics in the existing
transport. A client owns one endpoint operation and returns its result, including status,
headers, body and transport error. Expected statuses and business meaning belong in
expectations/assertions. Preserve raw results for malformed or negative requests; decoding
a success DTO must not hide the error response.

Represent reusable intent as typed data. Builders perform pure conversions to request
models; they do not invent expected values or perform I/O. Add a workflow only for real
orchestration, preparation or bounded observation. Reuse the existing layering in small
projects instead of adding pass-through wrappers.

Axiom fixtures own attempt-scoped clients and data; runner resources may own safe shared
configuration or transports. One owner closes each connection. Resolving a fixture twice
returns its cached value, so use an explicit factory when several fresh entities are needed.
Keep reset before preparation, and activate required side-effect fixtures explicitly.

## Implement and check

Declare the case, select its data, perform the action once, then verify the complete contract.
Pass the current context to requests and use bounded timeouts. Bind any toolset before use;
register new suite methods explicitly. Keep scenario-specific inputs visible in the case.

Check transport error and expected status before reading a success body. Compare payloads
with request data or requirements; verify persisted changes when required. Deletion needs
an absence check. Use the installed active test handle for real assertions; on current Axiom,
`cfg.TB()` preserves test-handle decorators while `cfg.T()` is the native handle. Preserve
the selected reporter's assertion adapter. `cfg.Assert` alone does not fail a test.

Run affected cases with `go test -count=1`, format and vet the changed packages. Exercise a
controlled incorrect result where practical. Report actual results and missing services.

[Axiom usage](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/usage)
