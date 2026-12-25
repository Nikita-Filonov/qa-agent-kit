# What should an HTTP failure leave in the report?

The check logs and attaches a summary built from the method, path and status. `caplog`
checks the same text sent to Allure. The path in this example contains no sensitive data.

[Example and test](test_response.py) · [Full project][reporting]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q reporting
```

**Try it.** Use the full request URL. The test catches the query value in the log. Run
with `--alluredir` pointing to a fresh directory to inspect the attachment.

[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/reporting.py
