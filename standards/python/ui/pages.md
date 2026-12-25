# What should a page know about its components?

A page owns access to one screen and the relationships between its major components. The
scenario selects the state to verify. Keep navigation explicit so a test can inspect the
screen after a change without inadvertently reloading it.

[python/projects/tasks-ui/pages/tasks_page.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/pages/tasks_page.py#L13-L30)

```python
@dataclass(frozen=True)
class CheckVisibleParams:
    tasks: list[Task]


class TasksPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = Text(page, '[data-testid="tasks-page-title"]', "page title")
        self.task_form = TaskFormComponent(page)
        self.task_list = TaskListComponent(page)

    @allure.step("Check the Todo page")
    def check_visible(self, params: CheckVisibleParams) -> None:
        self.title.check_visible()
        self.title.check_text("Todo list")
        self.task_form.check_visible()
        self.task_list.check_visible(params.tasks)
```

The initial page check establishes a loaded heading, empty form and the supplied list. After
deletion the test narrows its checks to the changed list. Reopening the page here could make a
stale UI pass because navigation would fetch correct data.

## Choose a check signature

A named `CheckVisibleParams` is useful when a page groups expectations that can evolve
together. Keep independent components accessible. A large bag of optional flags can silently
skip required checks. A button that only needs a task ID can accept that ID directly.

The [board exercise][pages-guide] puts the route
template in the page. [Tasks][base-page]
uses a shared route enum and an explicit visit. Preserve whichever convention the project
uses. Both allow a test to decide when to navigate.

## Expose a missed refresh

A stale row can survive a successful DELETE if the frontend omits its list refresh. The
[deletion case][test-tasks] must
fail without a manual reload. Confirm that all assets loaded and that the failure identifies
the stale row. See [route setup][browser-lifecycle].

[pages-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/pages/README.md
[base-page]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/pages/base_page.py
[test-tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tests/tasks/test_tasks.py
[browser-lifecycle]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/browser-lifecycle.md
