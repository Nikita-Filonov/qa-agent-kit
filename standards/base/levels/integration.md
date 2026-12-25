# Prove a handoff across one real boundary

A missing reservation can originate in the order service, the broker path or the warehouse.
Split these risks when the contract gives you an observable handoff. Choose what to replace by
looking at the failure you want to detect.

## Three independent checks

| Test                              | Trigger            | Evidence                      | Still unknown          |
| --------------------------------- | ------------------ | ----------------------------- | ---------------------- |
| [Producing][test-create-order]    | Real HTTP create   | Event topic, key and payload  | Warehouse behavior     |
| [Consuming][test-reservation]     | Known broker input | Reservation and stock         | Real producer behavior |
| [Processing][test-stock-decision] | Known broker input | First matching stock decision | Final order state      |

A consumer test can deliberately build an event that the current producer would never emit.
Record which version of the contract permits it. Keep producer and consumer checks independent
enough to detect a serializer disagreement.

## Before the trigger

Establish the observer’s starting point before an action can emit a record. Share a fresh
business ID when the caller owns it. If the server assigns it, capture the earlier position
and correlate after decoding the receipt. See
[Kafka observation][kafka].

## Choose which identities must agree

Order publication checks the server-assigned ID against both key and payload. The stock
service creates a new event for its own decision. Carry forward the business identity and
check that the new envelope has a different event identity. Requiring the same event ID for
both messages would reject the intended behavior.

[python/projects/orders/expectations/events.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/events.py#L26-L39)

```python
@allure.step("Verify the stock decision message")
def verify_stock_decision_message(
    message: Message, source: OrderCreated, reason: RejectionReason | None
) -> None:
    topic = Topic.STOCK_RESERVED if reason is None else Topic.STOCK_REJECTED
    assert_message_metadata(message, topic, str(source.order_id).encode())
    event = decode_stock_decision(message)
    assert_equal(event.event_type, topic, "event type")
    assert_not_equal(event.event_id, source.event_id, "event ID")
    assert_equal(event.order_id, source.order_id, "order ID")
    assert_equal(event.sku, source.sku, "order SKU")
    assert_equal(event.quantity, source.quantity, "order quantity")
    if isinstance(event, StockRejected):
        assert_equal(event.reason, reason, "rejection reason")
```

A stock rejection should still carry the requested SKU and quantity. The rejection topic alone
would accept a decision about another order. Checking only the payload would miss a key that
sends a later update to a different partition. Use
[correlation][kafka] to retain a partially wrong message for
diagnosis.

## Detect the wrong handoff

Deliver an event with a correct order ID and a wrong key. A reader filtering solely on key may
report a timeout. A reader able to match the payload ID can present the bad key to the
assertion. Preserve enough transport metadata to tell those failures apart.

A direct database seed is reasonable for a read filter. It bypasses deserialization, so it
cannot substitute for consumption in this test.

[test-create-order]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/orders/test_create_order.py
[test-reservation]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation.py
[test-stock-decision]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_stock_decision.py
[kafka]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/clients/kafka.md
