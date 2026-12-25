# When should the caller get the raw response?

The factory sets the base URL and timeout. The base client sets JSON headers.
`OrdersClient.get_order_api` leaves a 404 intact for a negative test. `get_order` checks
the status and parses an `Order` for setup.

[Implementation](orders.py) · [Test](test_orders.py) · [Full project][client]

Run from `examples/python/concepts` after [setup](../../SETUP.md).

```bash
python -m pytest -q clients/http
```

**Try it.** Move `raise_for_status()` into `get_order_api`. The missing-order test can no
longer check the server’s error body.

[client]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/clients/http/users/client.py
