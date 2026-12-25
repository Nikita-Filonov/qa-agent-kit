from uuid import uuid4

from builders.orders import OrderData, build_create_order_request, build_order_created


def test_only_the_event_carries_delivery_identity() -> None:
    order = OrderData(sku="TEA", quantity=3)
    order_id = uuid4()
    event_id = uuid4()

    request = build_create_order_request(order)
    event = build_order_created(order, order_id=order_id, event_id=event_id)

    assert request.model_dump() == {"sku": "TEA", "quantity": 3}
    assert event.model_dump(mode="json") == {
        "sku": "TEA",
        "quantity": 3,
        "order_id": str(order_id),
        "event_id": str(event_id),
    }
