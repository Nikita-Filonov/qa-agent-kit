from dataclasses import dataclass

import allure


@dataclass(frozen=True)
class Reservation:
    order_id: str
    quantity: int


def assert_equal(actual: object, expected: object, field: str) -> None:
    with allure.step(f"Check {field}"):
        assert actual == expected, f"{field}: expected {expected!r}, got {actual!r}"


@allure.step("Check the reservation against the order")
def assert_reservation(actual: Reservation, expected: Reservation) -> None:
    assert_equal(actual.order_id, expected.order_id, "reservation order ID")
    assert_equal(actual.quantity, expected.quantity, "reserved quantity")
