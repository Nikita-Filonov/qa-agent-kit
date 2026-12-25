---
name: python-write-ui-tests
description: "Write or extend Python Playwright tests in pytest using page objects, components and reusable elements. Cover user-visible state changes and interactions."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Test a user-visible change with Playwright

Identify what the user sees before and after the action. Inspect the actual DOM,
nearby tests and the project's sync or async API. Use the product contract to decide
what should happen. Check which responses come from real services and which are routed.

## Put each interaction in the right place

- A [page](standards/python/ui/pages.md) composes the screen and owns navigation.
  See [TasksPage](examples/python/projects/tasks-ui/pages/tasks_page.py).
- A [component](standards/python/ui/components.md) models a form, list or row. Scope
  repeated actions to a stable identity as in the [task row](examples/python/projects/tasks-ui/components/task_view.py).
- An [element](standards/python/ui/elements.md) wraps a reusable control. Keep
  [locators](standards/python/ui/locators.md) with their owner. Resolve ambiguity by
  narrowing the container. Use position only for a check that depends on order.
  Within a row, prefer roles, exact visible text or stable test IDs over styling tags.

Reuse existing wrappers and domain methods. If the project uses Allure, report meaningful
actions and checks. Keep scenario inputs and expected business outcomes visible in the test.

## Prove the transition

In [Tasks](examples/python/projects/tasks-ui/tests/tasks/test_tasks.py), first show that
both rows exist. Delete one by ID. Check its disappearance, the exact survivors and the
outgoing target. A loop over expected rows alone misses an extra row. When routing
data, confirm the expected read occurred before trusting the rendered state. Count
the relevant API calls separately from incidental requests for styles or images.

Use Playwright's retrying assertions. In async tests await actions and assertions,
including fixture cleanup. For [browser lifecycle](standards/python/ui/browser-lifecycle.md),
install routes before navigation, finalize traces before closing the context and collect
completed videos afterward. Isolate server data separately from browser state.

Run the case with its neighbors. Check which failure artifacts the runner retained.
Report what the browser proves and which backend effects remain unverified.
