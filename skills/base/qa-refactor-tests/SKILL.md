---
name: qa-refactor-tests
description: "Restructure existing automated tests, extract shared behavior or migrate helpers while preserving case selection, assertions and resource lifetimes."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Refactor tests without losing checks

Identify the maintenance problem and a representative caller. Capture its current
selection and result before editing. Keep intentional behavior changes separate.

## Preserve each observation

Build a short [before and after comparison](standards/base/quality/refactoring.md) for
the affected cases. Record inputs, variants, public operation, trigger count, observation
order, asserted effects, cleanup and report identity. Include an existing failure path
where available.

Move a decision to the smallest owner that can make it. Use the
[extraction criteria](standards/base/architecture/abstraction-boundaries.md) when
two callers share syntax but handle failures differently. Preserve raw responses for
negative cases and the original real or mocked boundary.

For a delayed result, compare the [reservation reader](examples/python/projects/orders/workflows/reservations.py)
with the [stopping rules](standards/base/principles/eventual-consistency.md) and
[controlled reads](examples/python/concepts/polling/test_projection.py). Moving a retry into
the client would change every caller that needs to observe the first response.

## Compare the result

Run the same selection and compare case IDs, checks and teardown with the baseline.
Check all affected consumers of shared fixtures. Where practical, supply a known wrong
result to a focused check and verify the same diagnostic still fires. Inspect remaining
callers before removing old paths.

Summarize the moved responsibilities, verification commands and any differences that
still need a decision.
