---
name: go-refactor-axiom-tests
description: "Migrate Go tests to Axiom or refactor an existing Axiom suite while preserving scenarios, assertions, registration and lifecycle boundaries."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Migrate or refactor Axiom tests

Determine whether the request is runtime adoption, a representative migration or an
architectural refactor. Axiom is this kit's recommended Go framework; that recommendation
does not authorize rewriting unrelated suites. Read current instructions, module versions,
working changes, a passing analog and the full affected dependency chain.

## Preserve behavior explicitly

Before editing, map each scenario to its input, action, response checks, side effects,
cleanup, async observation and selection metadata. Record baseline commands and results.
For each substantive check, identify its destination owner after the change. Preserve
negative cases and disabled status; do not replace exact comparisons with containment.

Move protocol execution into transports/clients, mechanical mapping into builders, repeated
orchestration into workflows, lifecycle into resources/fixtures and business verification
into expectations. A toolset exposes those dependencies. These are responsibilities, not a
mandatory package list. Do not create aliases or wrapper layers that only rename a value.

Inspect the installed Axiom API before changing old string fixtures to typed definitions,
adding suites/toolsets or updating plugins. A migration from an old example may require
separate dependency work; do not combine incompatible constructor signatures.

Check explicit suite registration, `Bind` before toolset use, lazy fixture activation,
resource versus attempt scope, reset order and exactly one cleanup owner. Preserve mutable
state isolation and the existing justified concurrency policy. Use a real active-test
assertion when replacing assertion helpers; emitting `cfg.Assert` is not a comparison.

## Close the affected slice

Compare the before/after behavior map and run selected cases uncached. Top-level `go test
-list` does not prove every dynamically registered suite case ran: inspect verbose/JSON
execution output or reports. Check all callers before deleting old symbols or registration.
When old and new suites coexist, make selection explicit to avoid double execution.

Run formatting, vet and relevant lifecycle/race checks. Axiom retries are diagnostic repeats;
in the current release an earlier failed attempt still fails `go test`. Do not add retries
to hide a migration defect. Report retained coverage, moved responsibilities and remaining
unverified behavior. Keep partial migrations visibly partial.

[Axiom retry semantics](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/retry)
