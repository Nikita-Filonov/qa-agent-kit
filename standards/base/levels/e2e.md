# Follow a journey to the actor’s result

An order receipt, a warehouse reservation and a final order decision answer three different
questions. State which of them the actor relies on. Keep every transition needed to produce
that result inside the exercised path.

## Trace one SKU

[python/projects/orders/tests/orders/test_order_fulfillment.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/orders/test_order_fulfillment.py#L29-L36)

```python
        order = OrderData(sku=sku, quantity=stock_case.quantity)
        request = build_create_order_request(order)

        response = orders_client.create_order(request)

        created = verify_order_created_response(response, order)
        order_decision.verify(created.id, order, stock_case.reason)
        reservation.verify(created.id, order, stock_case)
```

`prepare_stock` owns the initial balance. The POST returns the order identity and an initial
status. Later reads use that identity. A warehouse lookup alone would miss an order service
that never applies the decision.

The [case table][products] includes a
missing product and a real product whose last unit is sold. Both can end with no units
available to a new buyer. The warehouse evidence distinguishes absence from an existing
product with zero stock.

## Decide how far to inspect

If the customer only needs to see a confirmed order, check the order status. If the purchase
must also reserve three units, read the reservation and remaining stock through the warehouse
API. Keep intermediate Kafka offsets for debugging unless the test covers delivery itself.

## Identify a result that can still be wrong

| What the test has seen  | Failure still possible           | Observation that distinguishes it                         |
| ----------------------- | -------------------------------- | --------------------------------------------------------- |
| Receipt with a valid ID | No consumer ever sees the order  | A bounded read for the order decision                     |
| Order confirmed         | Warehouse debited the wrong SKU  | Reservation identity, requested SKU and quantity          |
| Matching reservation    | Stock was deducted twice         | Remaining balance for the test's private SKU              |
| Order rejected          | The rejection affected inventory | Original balance or the documented absence of the product |

A total journey deadline and a per-service timeout answer different questions. If the customer
must see a decision within a fixed interval, start the clock at submission. Give downstream
observation only the time that remains. A separate warehouse check used solely for diagnosis
should not change the recorded customer latency. The example checks eventual outcomes. It does
not measure an end-to-end latency objective.

## Challenge the last transition

Imagine the warehouse succeeds and the projection stops. Identify the bounded read that will
fail, the order ID in the diagnostic and the last observed state. Starting a new order to
recover would lose the failed journey. Use
[bounded observation][eventual-consistency] on the original one.

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[eventual-consistency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/principles/eventual-consistency.md
