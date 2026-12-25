# How do you isolate two tests on the same worker?

A run ID separates concurrent runs. A worker ID identifies the process. A fresh UUID
separates the cases within that process. Exclusive file creation simulates a store that
rejects duplicate keys.

[Example and test](test_keys.py) · [Full project][products]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q parallelism -n 2
```

**Try it.** Drop the UUID suffix and run four cases on two workers. At least two cases
must share a worker and collide.

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
