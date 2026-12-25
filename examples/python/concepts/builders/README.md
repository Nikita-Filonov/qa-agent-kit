# Which fields belong in the request and which belong in the event?

The scenario owns the SKU, quantity and both IDs. Two builders map the same `OrderData` to
different wire contracts. The HTTP caller has no event ID to send.

[Implementation](orders.py) · [Test](test_order_builders.py) · [Full project][events]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q builders
```

**Try it.** Swap `order_id` and `event_id`. Both are valid UUIDs, so only a check against
the original inputs catches the mix-up.

[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/builders/events.py
