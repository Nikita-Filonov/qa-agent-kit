---
name: python-write-ui-tests
description: "Write or extend Python Playwright tests using existing pages, components, element wrappers and pytest fixtures. Supports synchronous and asynchronous projects."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Write Python UI tests

Inspect pytest configuration, dependencies, one neighboring test and its complete page /
component / element path. Determine sync or async mode before editing. For async projects,
read [async execution](references/async.md).

## Build from the UI contract

Identify the user-visible behavior and expected outcome. Use the permitted local/test
application to confirm available elements and states; use requirements to decide what the
application should do. Browser exploration is evidence, not the test oracle.

Reuse Page Objects, Page Components and element wrappers already present. Keep selectors
in their owning layer. Use the project's stable test identifiers or semantic locator
conventions; verify uniqueness and scope repeated components to their container or ID.
Do not use an arbitrary first match to conceal an ambiguous locator.

Put reusable UI actions and state checks in the existing page/component layer. Keep the
test readable as a scenario, with explicit business expectations. Add a new element wrapper
only when it has a reusable responsibility such as logging, reporting or consistent checks.

## Data and execution

Prepare independent state through the existing fixtures. Use fresh browser contexts where
required; shared authentication does not imply shared mutable scenario state. Use Playwright
expectations for observable readiness. Avoid sleep-based synchronization.

Preserve the intended test boundary when mocking. Do not stub the very operation whose
backend behavior the test claims to verify. Check both presence and absence when required;
for example, deleting an item must make that item disappear.

## Verify and deliver

Run the targeted test and affected neighbors. Inspect trace/video/screenshot evidence on
failure. Ensure browser/context cleanup runs after failures and artifacts remain available.
Return the scenario, layers changed, exact command and result. If a browser or application
is unavailable, identify the unverified behavior rather than reporting a passed test.
