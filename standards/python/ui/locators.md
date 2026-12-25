# Does the selector identify the intended object?

Start from the user’s action and what identifies its target. A form with one submit button may
have a stable accessible name. A repeated list can contain two identical names. Narrow the
search to the intended row before selecting the action.

## Scope and order are independent

[python/projects/tasks-ui/components/task_list.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_list.py#L16-L21)

```python
    @allure.step("Check the tasks in display order")
    def check_visible(self, tasks: list[Task]) -> None:
        self.rows.check_count(len(tasks))
        for index, task in enumerate(tasks):
            self.rows.check_attribute("data-id", str(task.id), nth=index)
            self.task.check_visible(task)
```

`nth=index` checks the position promised by the list. The task component separately verifies
content by ID. A “delete the selected task” check should continue targeting the same ID when
another row is inserted above it. A “delete the first task” check should deliberately target
the changed first row.

Use stable roles or [test IDs](https://playwright.dev/python/docs/locators) agreed with the
frontend. A CSS template with numeric IDs works for the controlled Tasks markup. For arbitrary
text prefer an API that accepts a literal value. Do not interpolate unescaped user text into
selector syntax.

## Challenge the selector

1. Render equal titles and select the second ID. The first must survive.
2. Reverse the order while keeping both IDs. The order check should fail if order is
   contractual.
3. Add a duplicate control under the same scope. An action expecting uniqueness should expose
   the ambiguity.
4. Change a purely presentational wrapper while keeping the same visible text and role.
   A test of the content should still pass. Scope exact text to the intended row first.

Prefer retrying locator assertions for expected state. Reading a count once immediately after
a click can sample an intermediate render. See [element mechanics][elements].

[elements]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/elements.md
