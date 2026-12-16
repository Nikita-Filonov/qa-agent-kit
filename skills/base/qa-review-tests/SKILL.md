---
name: qa-review-tests
description: "Review test code for meaningful assertions, architecture reuse, data isolation and failure diagnostics. Use for test diffs or an explicitly requested test-quality review."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Review automated tests

Read the diff, affected callers, fixture lifecycle and the requirement or contract being
tested. Trace one successful execution and the failure the test is supposed to detect.

## Review the behavior

- Compare expected values with independent inputs or requirements. Flag expectations
  copied from the actual response when this makes the check tautological.
- Check status/error semantics, significant fields and required side effects. Schema
  validity alone does not prove business correctness.
- For deletion, check absence; for filtering, check excluded records; for lists, check
  cardinality when required. Checking only the remaining items can miss a defect.
- Verify mocks replace external dependencies rather than the behavior under test.
  Shared application and test validation code can reproduce the same defect on both sides.
- Examine cleanup on failure, resource closure, worker isolation and dependence on order.
- Check that waits observe a condition and have a deadline. Retries must not conceal a
  wrong expectation, duplicate a non-idempotent action or turn a failure into a pass.
- Follow existing abstractions without requiring an unrelated architecture migration.
- Assess whether logs, reports and traces explain a failure without exposing secrets.

Where practical, propose or run a small controlled defect in an isolated copy and confirm
that the relevant assertion fails for the intended reason. A collection error, connection
failure or setup error is not evidence of defect detection.

## Report

Lead with actionable findings: severity, file/line, concrete failure and suggested fix.
Separate confirmed defects from untested concerns and stylistic preferences. If no defect
is found, say so and identify the verification boundary. Do not silently rewrite code
when the request is only for review.
