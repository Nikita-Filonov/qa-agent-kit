# When should a module split?

Open the test that failed and predict the next file you would inspect. Its name should narrow
the search to a domain operation or lifecycle. Organize the test by behavior, even when the
same file carries several markers.

## A change to the Todo frontend

| Change                           | First file to inspect         |
| -------------------------------- | ----------------------------- |
| New field on the creation form   | [task_form.py][task-form]     |
| Delete button moved into a menu  | [task_view.py][task-view]     |
| Sort order changed               | [task_list.py][task-list]     |
| Page now loads a second asset    | [frontend.py][frontend]       |
| No screenshot after failure      | [browser.py][browser]         |
| Screenshot attachment is missing | [diagnostics.py][diagnostics] |

A page fixture should not become the place where all five changes land. Conversely, several
small checks for the same response can share a module. Splitting every assertion into a file
makes a single contract harder to review.

## Follow a change across services

Suppose the [new payment decision][project-structure] now includes a
decline code. Change the event schema and its builder together. Keep the mapping from a
decline to the expected order status in the Orders case data. A Kafka producer that supplies
the expected status would make the same implementation decide both sides of the comparison.

Keep the three service checks together in the fulfillment test while each takes a verified ID
and a few expected values. If another journey needs the same correlation and deadline, extract
that sequence into `workflows/fulfillment.py`. An expectation can then compare its
observations with the original purchase. Avoid moving a single call per client into a second
layer just to shorten the test.

## Preserve discovery

Move a fixture with its imports and register its new plugin path once. Confirm collection,
inspect the dependent fixture list and run a failing variant. A renamed file can also change
node IDs, CI filters and history. Check them before removing the old path. For naming a new
operation see [naming][naming].

[task-form]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_form.py
[task-view]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_view.py
[task-list]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_list.py
[frontend]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tools/frontend.py
[browser]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/fixtures/browser.py
[diagnostics]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tools/diagnostics.py
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/project-structure.md#add-payments-to-orders
[naming]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/conventions/naming.md
