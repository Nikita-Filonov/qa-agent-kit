---
rules:
  - Extract a helper when its callers share a responsibility and the call still explains the case.
---

# When does another layer earn its place?

Before extracting a helper, write the line that will replace its callers. If the new line
hides the only fact that distinguishes two scenarios, change the proposed interface.

## Start with the smallest useful unit

| Situation                          | Good first choice              | Reason to expand                                              |
| ---------------------------------- | ------------------------------ | ------------------------------------------------------------- |
| Check a single contractual status  | Direct assertion               | Several operations need the same protocol diagnostic          |
| Map an order to a request          | Pure function                  | Several variants share defaults or distinct encodings         |
| Read one product                   | Domain client method           | The caller must coordinate several reads or manage a deadline |
| Compare an order and a reservation | Function receiving both values | Acquiring and combining evidence recurs across tests          |
| Fill one field                     | Element                        | Several controls implement a form with its own behavior       |
| Select two records                 | Named values                   | Several callers need to distinguish target from survivor      |

A one-line method may still express a valuable boundary.
[Go toolset accessors][suite-tools]
postpone account creation until the case requests a private capability. Replacing the method
with an eagerly populated field changes behavior. By contrast, an alias for the entire toolset
session usually adds another name to remember.

## Decide by calling the code

In [Tasks][test-tasks], deleting a
row needs a target ID. The list checks survivors and their order. A generic “delete and verify
everything” operation would force every scenario to share the same expectations. A separate
class wrapping each ID would add ceremony without distinguishing the actors.

Ask what name describes the result, what state the helper owns and which dependency the caller
no longer needs to know. If all three answers are vague, keep the direct call. If two call
sites differ in retry policy or cleanup ownership, sharing their shape can make both less
reliable.

## What would force the abstraction to change?

Suppose two scenarios both call `get_product`. One checks a missing SKU. The other must wait
for a fresh inventory projection. Their HTTP request is identical. Their treatment of a 404
differs.

| Proposed extraction                                                    | Effect on the two callers                                                              |
| ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| One method returning the original response                             | Both can inspect the same endpoint                                                     |
| A retry in the base client                                             | The missing product case spends its budget waiting for a product that must stay absent |
| A separate reader with a version or state predicate                    | Only the projection case pays for observation                                          |
| A generic `verify_product` with flags for waiting, absence and version | Each added flag creates more combinations the caller has to understand                 |

When only one test needs a single extra read, keep it visible. Extract a reader when the
operation has a repeat policy worth testing independently. Extract an expectation when the
business guarantee requires several observations that belong together. Reuse a field check
when both callers compare the same values under the same contract.

## Review a simplification

Inline the proposed proxy on paper. Keep it if doing so would duplicate a decision about
scope, contract, diagnostics or ordering. Otherwise delete the proxy. Read the resulting test
and check that the input, action and expected effect are still visible.

[suite-tools]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go
[test-tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tests/tasks/test_tasks.py
