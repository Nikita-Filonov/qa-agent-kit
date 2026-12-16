---
name: qa-design-test-scenarios
description: "Design test scenarios from requirements and contracts, including expected outcomes, preparation, test level and coverage gaps. Use before implementing new behavior checks."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Design test scenarios

Read the requirement, contract, relevant existing tests and known incidents. Record where
each expected outcome comes from. If a material business rule is missing or conflicting,
ask for that rule; continue only with scenarios whose expectations are supported.

## Select useful checks

For each behavior, consider equivalence classes, boundaries, invalid inputs, authorization,
state transitions and relevant failure modes. Select the smallest test level that can
observe the behavior. Use UI for UI behavior, and integration or API checks for contracts
that do not require a browser. Avoid duplicating the same assertion at every level.

Describe each proposed scenario using:

| Field | Meaning |
| --- | --- |
| Requirement | Source and behavior under test |
| Preconditions | State, identity and dependency behavior |
| Action | The operation exercised |
| Expected result | Observable values, errors and side effects |
| Isolation | Ownership, cleanup and parallel-run assumptions |
| Evidence | What would prove the test detects an incorrect result |

For asynchronous systems, specify correlation and an observable completion condition with
a bounded wait. For negative cases, distinguish invalid syntax, missing resources and
permission failures instead of accepting any non-success response.

## Finish

Return prioritized scenarios, their overlap with existing coverage and any open questions.
State what remains outside scope. A scenario is ready when its expected result can be
implemented without inventing a business rule. Do not treat discovery of an endpoint or
UI element as evidence that its behavior is covered.
