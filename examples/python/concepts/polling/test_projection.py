from collections.abc import Callable
from http import HTTPStatus
from unittest.mock import Mock

import pytest
from httpx import Response


def _is_pending(response: Response, order_id: str) -> bool:
    if response.status_code != HTTPStatus.OK:
        return False
    order = response.json()
    return order["id"] == order_id and order["status"] == "PENDING"


def read_decision(read: Callable[[str], Response], order_id: str, *, attempts: int = 3) -> Response:
    """A scripted reader keeps this example independent of a network and clock."""
    for _ in range(attempts):
        response = read(order_id)
        if not _is_pending(response, order_id):
            return response
    raise TimeoutError(f"Order {order_id} still pending after {attempts} reads")


def _order(status: str, order_id: str = "42") -> Response:
    return Response(HTTPStatus.OK, json={"id": order_id, "status": status})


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


def test_pending_reads_have_a_budget() -> None:
    read = Mock(return_value=_order("PENDING"))

    with pytest.raises(TimeoutError, match="42 still pending after 3 reads"):
        read_decision(read, "42", attempts=3)

    assert read.call_count == 3
