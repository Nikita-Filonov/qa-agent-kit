# Will a matching quantity hide the wrong order?

`assert_equal` owns the failure message. `assert_reservation` names and compares the
domain fields. It accepts values, so the tests can check diagnostic messages without a
client.

[Implementation](orders.py) · [Test](test_reservation.py) · [Full project][base]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q assertions
```

**Try it.** Remove the order ID comparison. The wrong-order test reports that the expected
assertion never fired.

[base]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/assertions/base.py
