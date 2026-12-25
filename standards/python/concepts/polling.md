# How should a reader decide to wait?

Choose the narrowest predicate that means “this exact request is still in progress.” A loop
that catches every assertion failure can turn a 403, malformed response or rejection into a
misleading timeout.

[python/projects/orders/workflows/orders.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/orders.py#L13-L29)

```python
class OrderReader:
    def __init__(self, client: OrdersHTTPClient) -> None:
        self.client = client

    @allure.step("Wait for the final order decision")
    @summarize_http_poll()
    def wait_for_decision(self, order_id: UUID) -> Response:
        def read(timeout: float) -> Response:
            return self.client.get_order(order_id, timeout=timeout)

        def pending(response: Response) -> bool:
            if response.status_code != HTTPStatus.OK:
                return False
            order = OrderResponse.model_validate_json(response.content).order
            return order.id == order_id and order.status == OrderStatus.PENDING

        return poll_while(read, pending, description=f"order {order_id} to leave PENDING")
```

The client accepts a per-call timeout and returns one response. The reader recognizes pending
for the original identity. A final rejection reaches the expectation immediately even when the
test wanted success. A schema error during classification also ends the wait.

## A different reader, a different predicate

[ReservationReader][reservations] treats
a specific 404 body as temporary. The same status for an unknown route should be visible to
the caller. Do not teach a generic HTTP helper to retry every 404. A synchronous read of a
deleted entity may require that very status.

## Bound the observation

[The polling primitive][polling] computes a
deadline using a monotonic clock, gives each read the smaller of its remaining and per-request
budgets, then caps the sleep. A blocking dependency must honor the supplied timeout. Some
clients enforce separate phase timeouts, so check actual elapsed behavior when a hard
wall-clock limit matters.

## Exercise the boundary of the budget

Suppose an observation has 300 ms left, each request may take 500 ms and the configured pause
is 100 ms. The next read receives 300 ms. If it returns pending after 260 ms, the pause can
consume at most the remaining 40 ms. The next iteration must check the clock before issuing a
request.

[python/projects/orders/tools/polling.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/polling.py#L17-L23)

```python
    while (remaining := deadline - monotonic()) > 0:
        result = read(min(remaining, settings.request_timeout_seconds))
        attempts += 1
        if not pending(result):
            return result

        sleep(min(settings.poll_interval_seconds, max(0, deadline - monotonic())))
```

A per-call timeout only helps when the transport applies it. The example checks time before
starting a read. If a transport returns a terminal value late, the helper returns that value.
For a contractual response-time limit, also measure elapsed time at completion and enforce the
limit where the latency is part of the assertion.

## Match assertions to the reader being exercised

The [scripted projection][test-projection]
isolates the stop condition. Its first response is always pending for order 42. The next item
varies, followed by a confirmation that should remain unread.

| Script for order 42                  | Reads | Expected result                                        |
| ------------------------------------ | ----- | ------------------------------------------------------ |
| Pending, confirmed, confirmed        | 2     | The first confirmation object                          |
| Pending, rejected, confirmed         | 2     | Rejection                                              |
| Pending, order 99 pending, confirmed | 2     | The response for order 99, ready for an identity check |
| Pending, forbidden, confirmed        | 2     | The forbidden response                                 |
| Always pending with a limit of three | 3     | Timeout naming order 42 and the read count             |

[python/concepts/polling/test_projection.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/polling/test_projection.py#L29-L45)

```python
@pytest.mark.parametrize(
    "terminal",
    [
        _order("CONFIRMED"),
        _order("REJECTED"),
        _order("PENDING", order_id="99"),
        Response(HTTPStatus.FORBIDDEN, json={"detail": "Forbidden"}),
    ],
    ids=["confirmed", "rejected", "wrong-order", "forbidden"],
)
def test_first_terminal_result_reaches_the_assertion(terminal: Response) -> None:
    read = Mock(side_effect=[_order("PENDING"), terminal, _order("CONFIRMED")])

    result = read_decision(read, "42")

    assert result is terminal
    assert read.call_count == 2
```

The [exercise][polling-guide] uses an attempt limit and
a small JSON shape. It does not exercise the clock or the Orders schema. For
[OrderReader][orders] add separate
boundary checks when modifying it. A rejection on the first read must stop immediately. A
malformed 200 must fail validation before any second read. A pending response that exhausts
the budget must leave no time for another call.

On timeout, report the order ID, read count and last known status. The
[HTTP summary][reporting] keeps the last
response. A response object's `repr` alone may show just the HTTP status for several distinct
business states.

[reservations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/reservations.py
[polling]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/polling.py
[test-projection]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/polling/test_projection.py
[polling-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/polling/README.md
[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/orders.py
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/reporting.py
