# Which responses justify another read?

A scripted reader retries only `PENDING` for the requested order. A rejection, another ID
or a 403 must reach the caller immediately. An attempt limit makes the example
deterministic. The live reader also applies a [time
budget][polling].

[Example and test](test_projection.py) · [Full project][orders]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q polling
```

**Try it.** Retry until `CONFIRMED`. A later scripted success masks the first rejection.

[polling]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/polling.py
[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/orders.py
