from http import HTTPStatus

import httpx

from clients.http.orders import Order, OrdersClient, build_http_client


def _catalog(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/orders/42":
        return httpx.Response(HTTPStatus.OK, json={"id": 42, "sku": "TEA"})
    return httpx.Response(HTTPStatus.NOT_FOUND, json={"detail": f"Missing {request.url.path}"})


def test_read_order() -> None:
    with build_http_client(httpx.MockTransport(_catalog)) as http:
        order = OrdersClient(http).get_order(42)

    assert order == Order(id=42, sku="TEA")


def test_missing_order() -> None:
    with build_http_client(httpx.MockTransport(_catalog)) as http:
        response = OrdersClient(http).get_order_api(13)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {"detail": "Missing /orders/13"}
