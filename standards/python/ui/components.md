# Is a task row an element or a component?

A row can contain a title, an enabled Delete button and a menu. Its behavior depends on the
relationship between those controls. Model that relationship as a component. Declaring
`class TaskRow(BaseElement)` exposes generic operations on the whole row and leaves the child
controls without a clear owner.

## Which object gets the method?

| Change                           | Owner               |
| -------------------------------- | ------------------- |
| Consistent click and diagnostics | Button              |
| Type into one field              | `Input`             |
| Enter a title and submit         | `TaskFormComponent` |
| Delete one identified task       | `TaskViewComponent` |
| Count rows and check their order | `TaskListComponent` |
| Compose form, list and heading   | `TasksPage`         |

[python/projects/tasks-ui/components/task_view.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_view.py#L23-L30)

```python
    @allure.step("Check task {task}")
    def check_visible(self, task: Task) -> None:
        self.root.check_visible(task_id=task.id)
        self.root.check_attribute("data-id", str(task.id), task_id=task.id)
        self.title.check_visible(task_id=task.id)
        self.title.check_text(task.title, task_id=task.id)
        self.delete_button.check_visible(task_id=task.id)
        self.delete_button.check_enabled(task_id=task.id)
```

Compare the
[small component][task-view-component] with
the [project test][test-tasks]. The
[constructor][task-view] scopes each
child to a row. The same component instance can operate on different IDs. Keeping the current
task in a mutable field would make the next operation depend on the preceding check.

## Two tasks named Ship

Open the [component exercise][components-guide]. Both
rows have the same title. Delete task 9, verify its controls are gone and check task 7 again.
Hardcode the first button to see why visibility of the remaining title alone proves too
little.

The project goes further. It checks the row itself left the DOM, the list cardinality and
order, and the recorded write. For a UI that intentionally retains hidden rows, adapt the
absence check to the visibility contract. A hidden row and a detached row are different
outcomes.

## Preserve scope when a control repeats

[python/projects/tasks-ui/components/task_view.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_view.py#L11-L21)

```python
class TaskViewComponent(BaseComponent):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        row = '#task-list > li[data-testid="tasks-page-task-item-{task_id}"]'
        self.root = BaseElement(page, row, "task row")
        self.title = Text(
            page, row + ' [data-testid="tasks-page-task-title-{task_id}"]', "task title"
        )
        self.delete_button = Button(
            page, row + ' [data-testid="tasks-page-delete-task-button-{task_id}"]', "Delete"
        )
```

The row template carries the task identity. Each child is located under that row. A separate
global search for the title and another for the button could satisfy two checks against
different rows. Resolving the ID at operation time also lets a new render replace the DOM
nodes without invalidating the component.

A list can require an exact order and still identify its actions by ID. Check each position
against the expected identity, then delegate control checks to that identity's component. Use
[position-based lookup][locators] for a user action that actually means “delete the first
item.” A helper that silently uses the first match when an ID is missing changes the tested
operation.

Check the component with a row whose title is correct and whose delete control is missing.
Leave the neighboring control intact. A failure should identify the missing control and the
target row. A page-wide button search can pass by borrowing the neighbor’s button.

## Avoid a second page object

The component receives the page or a scoped parent. It does not navigate, register routes,
seed API data or decide which task should remain. Keep those choices in the
[page and scenario][pages]. Use a plain element when there is only one control and no group
behavior.

[task-view-component]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/components/task_view_component.py
[test-tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tests/tasks/test_tasks.py
[task-view]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_view.py
[components-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/components/README.md
[locators]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/locators.md
[pages]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/pages.md
