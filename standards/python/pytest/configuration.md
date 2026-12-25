---
rules:
  - Verify the intended node IDs with the selected configuration, plugins and markers.
---

# What will pytest actually collect?

A module that imports successfully in an IDE may never run in CI. Reproduce the working
directory, interpreter, configuration path, plugin set and arguments used by the job. Check
the session header before changing paths.

## Make the entry point explainable

[python/projects/orders/conftest.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/conftest.py#L3-L11)

```python
pytest.register_assert_rewrite("assertions")

pytest_plugins = (
    "fixtures.expectations",
    "fixtures.http",
    "fixtures.kafka",
    "fixtures.products",
    "fixtures.workflows",
)
```

Orders registers helper assertions for rewriting before the fixture modules import them. Its
[pytest.ini][pytest] declares the test root and
marker vocabulary. The plugin list exposes fixture definitions. Only requested dependencies
and applicable automatic fixtures perform setup.

Keep environment selection out of collection when possible. A broker connection opened at
import time can prevent collection of HTTP tests on a machine with no Kafka. A plugin-specific
option in shared `addopts` also requires that plugin in every environment that reads those
options.

## Find the first missing case

From the selected project with its dependencies installed, compare
`python -m pytest --collect-only -q` with the same command plus the CI selection. Use
`--trace-config` to identify loaded plugins and `--fixtures-per-test` for the affected node.
Confirm an actual run separately. Collection cannot expose a failed setup.

A test file named like a sibling in another directory can collide under some import layouts.
[Concepts][concepts-pytest] uses importlib mode. Check the
package layout and
[pytest import guidance](https://docs.pytest.org/en/stable/explanation/pythonpath.html) before
changing a working project’s import mode.

[pytest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/pytest.ini
[concepts-pytest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/pytest.ini
