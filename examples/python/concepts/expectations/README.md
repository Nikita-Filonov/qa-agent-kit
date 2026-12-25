# How do you detect a double debit when the reservation looks right?

`ReservationExpectation` reads the reservation and stock from a warehouse client. It
delegates comparisons to [domain assertions](../assertions/orders.py). Ten units minus
three should leave seven. The test supplies four.

[Implementation](warehouse.py) · [Test](test_warehouse.py) · [Full project][warehouse]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q expectations
```

**Try it.** Remove the stock read. A correct reservation now hides the second debit and
the diagnostic test fails.

[warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/warehouse.py
