from unittest.mock import create_autospec

import pytest

from assertions.orders import Reservation
from expectations.warehouse import ReservationExpectation, WarehouseClient


def test_correct_reservation_cannot_hide_a_double_debit() -> None:
    client = create_autospec(WarehouseClient, instance=True)
    client.get_reservation.return_value = Reservation(order_id="A", quantity=3)
    client.get_stock.return_value = 4
    expected = Reservation(order_id="A", quantity=3)

    with pytest.raises(AssertionError, match="remaining stock: expected 7, got 4"):
        ReservationExpectation(client).verify(expected, sku="TEA", remaining=7)

    client.get_reservation.assert_called_once_with("A")
    client.get_stock.assert_called_once_with("TEA")
