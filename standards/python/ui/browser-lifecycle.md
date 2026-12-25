# Who owns browser state and failure evidence?

A browser process can be shared while contexts isolate cookies, storage and routes. Use a new
context for each independent actor when the workflow depends on authentication. Create a separate
server-side record for each case that mutates it, even when browser contexts are fresh.

## Route in the order the application needs

[python/projects/tasks-ui/fixtures/mocks.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/fixtures/mocks.py#L9-L14)

```python
@pytest.fixture
def tasks_api(page: Page) -> TasksAPI:
    serve_frontend(page)
    api = TasksAPI()
    page.route(f"{ORIGIN}{APIRoute.TASKS}**", api.handle)
    return api
```

[Frontend routing][frontend] registers a
catch-all denial first, then the allowed HTML and script. The API route comes later.
Playwright checks matching page handlers in reverse registration order. Register before
navigation. Installing a broad abort last can block the application’s own assets. Service
workers can intercept traffic before a page route sees it. Tasks blocks them because service
worker behavior is outside this test.

A script can successfully issue a DELETE and still leave a stale row. Check the DOM and the
recorded interaction. A route expectation alone cannot establish a successful render.

## Keep artifacts for the right phase

The [page fixture][browser] captures a
PNG on a failed call while the page is open. Its report lookup relies on the test environment
exposing `rep_call`. This is a call-phase check. A failure during browser creation needs
separate setup diagnostics. Keep plugin-managed tracing and video enabled where supported.

When a screenshot is missing, check the phase, `rep_call` and `page.is_closed()` before
debugging the output path. A missing trace or video belongs to the plugin configuration and
context shutdown. See
[Playwright routing](https://playwright.dev/python/docs/api/class-page#page-route).

[frontend]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tools/frontend.py
[browser]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/fixtures/browser.py
