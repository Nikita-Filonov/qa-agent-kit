---
name: qa-analyze-coverage
description: "Assess behavioral coverage from requirements, test code and run reports. Find missing or weak checks and prioritize gaps by the defects they could miss."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Analyze test coverage

Start with the decision the report should support. Record the build, filters, environment
and denominator. Keep line coverage, API operations, protobuf methods, UI interactions
and verified behaviors separate.

## Reconcile the evidence

- Map requirements to case IDs. Separate missing checks, decisions bypassed by a double,
  filtered cases and attempts blocked in setup. With source alone, mark execution unknown.
  Use [report accounting](standards/base/quality/reporting.md) when retries, setup failures
  or missing registrations make the counts disagree.
- Find the observation that could disprove each claim. A visited route can have no
  assertion. An asserted error can still hide a write. Check the inputs behind each
  [expected value](standards/base/principles/assertions.md).
- Identify what the test doubles remove. The [Tasks deletion](examples/python/projects/tasks-ui/tests/tasks/test_tasks.py)
  checks the DOM and outgoing request. A claim about storage needs a different observation.

## Prioritize gaps

Use the [coverage analysis](standards/base/quality/coverage.md) to propose a plausible
fault that the current suite would accept. For example, inspect the
[stock cases](examples/python/projects/orders/testdata/products.py) and the
[setup guard](examples/python/projects/orders/fixtures/products.py). A sale ending at zero
never exercises setup for a product starting at zero.

Return a ranked list with the requirement, existing evidence, escaping fault and smallest
additional check. Count new input partitions separately from the number of tests that
[inherit a row](standards/base/quality/add-scenario.md). Mark unavailable measurements
as unknown. Only compute a percentage when the population and observed subset are known.
