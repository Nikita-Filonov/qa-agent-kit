---
name: qa-review-tests
description: "Review test changes or a test suite for false positives, regressions, isolation failures and misleading diagnostics. Report actionable findings with paths and evidence."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Review automated tests

Read the requested diff or paths, their callers and the contract. For a suite review,
identify the entry points and prioritize cases with shared state or high-impact effects.
Leave the working tree untouched unless fixes were requested.

## Trace the failure the test should catch

Start with one concrete scenario. Follow its data into the action and its expected values
into the deepest helper. Use the [review guide](standards/base/quality/review.md) to
distinguish a missing check from one already performed inside a component.

- Could an incorrect implementation return success and still pass? Check
  [expected-value sources](standards/base/principles/assertions.md), identity, error branch,
  required side effects and unaffected records.
- In [Tasks](examples/python/projects/tasks-ui/tests/tasks/test_tasks.py), follow deletion
  through the [list component](examples/python/projects/tasks-ui/components/task_list.py)
  and the [request log](examples/python/projects/tasks-ui/assertions/tasks.py). Removing
  the wrong row, deleting both rows and sending two requests are different defects.
- Check failure during setup, concurrent ownership, deadlines and whether a retry repeats
  the action. Verify that mocks leave the tested decision in the real code path.
- For shared helpers, identify the callers whose behavior changes. Apply the
  [abstraction check](standards/base/architecture/abstraction-boundaries.md) before
  recommending a new layer.

## Report findings first

For each finding give severity, file and line, the triggering input, concrete consequence
and smallest correction. Distinguish reproduced failures from reasoned risks. Put optional
style suggestions last. If there are no actionable findings, state what was inspected
and what remains unverified.
