# Tasks · Playwright

[Task tests](tests/tasks/test_tasks.py) drive the original Todo JavaScript in
Chromium. Playwright serves the HTML and script from the checkout, routes API
calls to a [per-page task store](mocks/tasks.py) and blocks external requests.
No backend or web server is required.

```bash
git clone https://github.com/Nikita-Filonov/python-ui-mock-tests.git target
git -C target switch --detach d23c17e3606dd15d7de22d709648e8193e403402
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt \
  python -m playwright install chromium --only-shell
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt python -m pytest -q
```

The [page](pages/tasks_page.py) composes a [form](components/task_form.py) and
a [list](components/task_list.py). The [task component](components/task_view.py) checks
that the selected ID leaves the DOM. The list checks the count, IDs, order and visible
titles. The write log catches duplicate requests.

On failure pytest-playwright keeps the trace and video in `test-results/`. If the test
body fails while the page is open, the [browser fixture](fixtures/browser.py) also
saves a PNG there. To include it in Allure, add `--alluredir` with a fresh directory
to the pytest command.

Based on [python-ui-tests](https://github.com/Nikita-Filonov/python-ui-tests)
and [python-ui-mock-tests](https://github.com/Nikita-Filonov/python-ui-mock-tests).
