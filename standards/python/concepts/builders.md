---
rules:
  - Pass scenario inputs to builders explicitly. Let the test choose which identities are shared.
---

# What should a builder decide?

Start with the facts the caller knows. The same SKU and quantity can enter a create request or
a simulated upstream event. A builder maps them to the selected representation. The caller
chooses the scenario and the identity relationships.

[python/concepts/builders/orders.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/builders/orders.py#L25-L32)

```python
def build_create_order_request(order: OrderData) -> CreateOrderRequest:
    return CreateOrderRequest(sku=order.sku, quantity=order.quantity)


def build_order_created(order: OrderData, *, order_id: UUID, event_id: UUID) -> OrderCreated:
    return OrderCreated(
        order_id=order_id, event_id=event_id, sku=order.sku, quantity=order.quantity
    )
```

The [order builder exercise][builders-guide] uses
distinct identities. Its
[focused test][test-order-builders] compares
both serialized shapes. A swap between the order ID and event ID passes type validation. Check
each against its original source.

## Preserve the operation under test

For a real producer test submit the HTTP request and decode the actual record independently.
Building a second copy of the production event with the same mapping logic can reproduce the
producer defect in the expected value. For a consumer test, constructing that input is
legitimate setup.

A [replay][events] preserves the event
when asked to deliver the same envelope and copies only the selected field for a fresh event.
If changing several fields requires revalidation, construct a validated model. Keep generated
defaults for unrelated data explicit at the [test data boundary][test-data].

A single constructor call with obvious fields may already express the entire operation.
Extract a builder when the mapping itself deserves a name, has competing variants or recurs
across callers.

[builders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/builders/README.md
[test-order-builders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/builders/test_order_builders.py
[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/builders/events.py
[test-data]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/test-data.md
