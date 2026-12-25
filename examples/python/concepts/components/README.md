# How do you delete the right task when two titles match?

The task component receives the page once. Its title and button take the task ID on each
action. The [form](task_form_component.py) groups title entry and submission. Only the
[page](../pages/tasks_page.py) knows the route.

[Implementation](task_view_component.py) · [Test](test_task_components.py) · [Full project][task-view]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q components
```

**Try it.** Hardcode task 7 in `delete`. Both titles say Ship. Checking the removed
controls and the surviving task catches the error.

[task-view]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_view.py
