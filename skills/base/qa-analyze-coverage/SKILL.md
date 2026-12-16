---
name: qa-analyze-coverage
description: "Analyze behavioral gaps using requirements, test code and API or UI coverage reports. Use to decide which tests are missing; distinguish execution coverage from assertion quality."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Analyze test coverage

Read requirements and contracts alongside tests and any available coverage artifacts.
Record the scope, build/version and run that produced each report. Do not compare unrelated
runs as if they measured the same system.

## Connect measurements to behavior

Map requirements to scenarios and observable assertions. Keep separate:

- executed lines or branches;
- visited UI elements;
- called endpoint/method/status combinations;
- exercised protobuf services and methods;
- verified business behaviors and failure modes.

A route hit or a clicked element only proves interaction. Read the corresponding test to
check its oracle, negative paths and relevant side effects. Identify false confidence:
unasserted responses, mocked-away behavior and tests that only check visibility or success.

For each gap, name the requirement, missing scenario, suitable level, necessary data and
expected outcome. Prioritize risk and likely defects over raising a percentage. Where
instrumentation is missing, propose a bounded measurement task separately from adding tests.

## Deliver

Return a traceable gap list and the report limitations. Do not invent coverage percentages
from filename counts or a code search. Mark unmeasured behavior as unknown. Recommend
controlled defect checks for high-risk assertions when appropriate.
