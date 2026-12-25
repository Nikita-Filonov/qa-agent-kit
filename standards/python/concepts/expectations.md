# When should a check fetch more evidence?

A reservation with the right ID and quantity can coexist with a double stock debit. When
several tests need both observations, give that guarantee a name and inject the dependencies
required to check it.

[python/projects/orders/expectations/warehouse.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/warehouse.py#L76-L82)

```python
    @allure.step("Verify reservation and remaining stock")
    def verify(self, order_id: UUID, expected: OrderData, case: StockCase) -> ReservationSchema:
        response = self.reader.wait_for_reservation(order_id)
        reservation = verify_reservation(response, order_id, expected, case.reason)
        product = self.client.get_product(expected.sku)
        verify_stock(product, expected.sku, case.remaining)
        return reservation
```

The test owns the order inputs and expected stock case. The reader owns the waiting policy.
The expectation chooses both observations and passes them to domain checks. Returning the
verified reservation gives the
[replay test][test-reservation-idempotency]
a snapshot with its original creation time.

## Should a wait move into a check?

- If callers must observe different transitions, leave acquisition explicit and compare the
  result separately.
- If every caller needs the first matching event and the same business checks, an expectation
  can call the observer. See
  [stock decisions][events].
- If the test already holds the only necessary response, pass it to a function. A second read
  can erase the failure being checked.
- If the timing itself is the subject, keep the observation point visible. Waiting for a
  replay commit belongs between delivery and the unchanged-state check.

A direct client read inside an expectation is reasonable for a single immediate lookup. A
workflow earns its place when the read needs a budget, correlation or sequencing.

## Keep the timing contract visible

[python/projects/orders/tests/warehouse/test_reservation_idempotency.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py#L38-L44)

```python
        original = reservation.verify(event.order_id, order, stock_case)

        replay = build_replayed_order_created(event, event_id=replay_event_id)
        delivery = orders_producer.publish_order_created(replay)

        warehouse_offsets.wait_for_commit(delivery)
        reservation.verify_unchanged(original, remaining=stock_case.remaining)
```

The first call can wait for the reservation to exist. That condition was already true before
the replay. Reusing it as the completion signal for delivery two would allow a read of
delivery one's state. The
[offset observer][offsets] follows the
newly acknowledged record. Its usefulness depends on
[when this consumer commits][kafka].

The two calls to the expectation have different inputs. The first compares the decision with
the original order. The second compares the current record with that verified snapshot. If a
replay replaces a reservation while preserving its business fields, checking `created_at` can
expose the replacement. A stored timestamp alone cannot establish how many database writes
occurred.

## Keep rejection branches precise

| Case               | Reservation evidence            | Product evidence                                         |
| ------------------ | ------------------------------- | -------------------------------------------------------- |
| Last unit sold     | Reserved for the right order    | Product exists with zero available                       |
| Insufficient stock | Rejected for insufficient stock | Original two units remain                                |
| Unknown SKU        | Rejected for an unknown SKU     | Product lookup still returns the agreed absence response |

A truthiness check on `remaining` merges two of these outcomes.
[The stock check][warehouse] branches
on `is None`. For an eventually updated stock projection, decide separately how to identify
its relevant version. The immediate product read in this project relies on the stock change
being visible with the reservation.

## Expose an incomplete check

The [warehouse exercise][expectations-guide] gives the
observer a correct reservation and just four units left after one purchase of three from ten.
It expects `remaining stock: expected 7, got 4`. If the expectation starts checking only the
reservation, `pytest.raises` reports that the assertion never fired. The test also checks
which order and SKU the observer read.

[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/events.py
[offsets]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/offsets.py
[kafka]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/clients/kafka.md
[warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/warehouse.py
[expectations-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/expectations/README.md
