# What belongs on the page when the form and card already exist?

`TasksPage` owns the board route, heading and composition. The test opens board 7, checks
the heading and form, then addresses one task through its component. A local route serves
the HTML.

[Implementation](tasks_page.py) · [Test](test_tasks_page.py) · [Full project][tasks-page]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q pages
```

**Try it.** Drop the board ID from the URL. The route handler rejects the navigation
before any heading checks.

[tasks-page]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/pages/tasks_page.py
