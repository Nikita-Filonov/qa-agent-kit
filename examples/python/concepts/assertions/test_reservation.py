import pytest

from assertions.orders import Reservation, assert_reservation


def test_equal_quantities_cannot_hide_a_different_order() -> None:
    expected = Reservation(order_id="A", quantity=3)
    actual = Reservation(order_id="B", quantity=3)

    with pytest.raises(AssertionError, match="reservation order ID: expected 'A', got 'B'"):
        assert_reservation(actual, expected)


def test_quantity_failure_identifies_the_field() -> None:
    with pytest.raises(AssertionError, match="reserved quantity: expected 3, got 2"):
        assert_reservation(
            Reservation(order_id="A", quantity=2), Reservation(order_id="A", quantity=3)
        )
