from typing import Protocol

from assertions.orders import Reservation, assert_equal, assert_reservation


class WarehouseClient(Protocol):
    def get_reservation(self, order_id: str) -> Reservation: ...
    def get_stock(self, sku: str) -> int: ...


class ReservationExpectation:
    def __init__(self, client: WarehouseClient) -> None:
        self.client = client

    def verify(self, expected: Reservation, *, sku: str, remaining: int) -> None:
        actual = self.client.get_reservation(expected.order_id)
        assert_reservation(actual, expected)
        assert_equal(self.client.get_stock(sku), remaining, "remaining stock")
