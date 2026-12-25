from dataclasses import dataclass
from uuid import UUID

from pydantic import BaseModel


@dataclass(frozen=True)
class OrderData:
    sku: str
    quantity: int


class CreateOrderRequest(BaseModel):
    sku: str
    quantity: int


class OrderCreated(BaseModel):
    order_id: UUID
    event_id: UUID
    sku: str
    quantity: int


def build_create_order_request(order: OrderData) -> CreateOrderRequest:
    return CreateOrderRequest(sku=order.sku, quantity=order.quantity)


def build_order_created(order: OrderData, *, order_id: UUID, event_id: UUID) -> OrderCreated:
    return OrderCreated(
        order_id=order_id, event_id=event_id, sku=order.sku, quantity=order.quantity
    )
