# Which environment variables configure a particular service?

`OrdersSettings` reads only the `ORDERS_` prefix. Tests set temporary values with
`monkeypatch` and construct fresh settings. An invalid deadline fails before a request can
start.

[Example and test](test_settings.py) · [Full project][config]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q configuration
```

**Try it.** Replace `PositiveFloat` with `float`. Zero now reaches the client and the
invalid-configuration test fails.

[config]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/config.py
