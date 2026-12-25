# Separate domain ownership from test selection

The warehouse owns both reservation and
[replay][test-reservation-idempotency].
Both tests carry `consuming` and `integration`. Only replay also carries `idempotency`. A
second copy under a Kafka folder can quietly diverge from the original.

[python/projects/orders/tests/warehouse/test_reservation.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation.py#L11-L32)

```python
@pytest.mark.regression
@pytest.mark.warehouse
@pytest.mark.integration
@pytest.mark.consuming
@allure.feature("Warehouse")
@allure.story("Stock reservation")
class TestReservation:
    @pytest.mark.usefixtures("prepare_stock")
    @allure.title("Warehouse records the reservation and updates stock [{param_id}]")
    def test_reservation(
        self,
        sku: str,
        stock_case: StockCase,
        orders_producer: OrdersKafkaProducer,
        reservation: ReservationExpectation,
    ) -> None:
        order = OrderCreatedData(sku=sku, quantity=stock_case.quantity)
        event = build_order_created(order)

        orders_producer.publish_order_created(event)

        reservation.verify(event.order_id, order, stock_case)
```

## Make marker meaning testable

| Selection in Orders                  | What should remain                                |
| ------------------------------------ | ------------------------------------------------- |
| `-m consuming`                       | Four stock variants and both replay variants      |
| `-m "consuming and not idempotency"` | Only the four stock variants                      |
| `-m "warehouse and e2e"`             | The four fulfillment variants across both domains |

These counts describe the
[current case table][products]. Compare
the IDs as well as the count. A new parameter can add a case while another disappears. Use
`python -m pytest --collect-only -q` with each expression and compare against
[the marker declarations][pytest].

Register markers and use strict marker checking to catch misspelled decorators. A registered
but misplaced mark still passes that check. An Allure feature organizes a report. Only rely on
it for execution selection when the project actually configures a corresponding filter.

A marker describes a property. If a dependency must start before the trigger, express that in
the [fixture graph][dependencies]. See
[pytest markers](https://docs.pytest.org/en/stable/how-to/mark.html).

[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[pytest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/pytest.ini
[dependencies]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/dependencies.md
