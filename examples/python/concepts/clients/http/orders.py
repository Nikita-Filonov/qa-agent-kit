import httpx
from pydantic import BaseModel, ConfigDict


class Order(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    id: int
    sku: str


def build_http_client(transport: httpx.BaseTransport) -> httpx.Client:
    return httpx.Client(base_url="https://orders.example", timeout=2, transport=transport)


class HTTPClient:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    def get(self, path: str) -> httpx.Response:
        return self.client.get(path, headers={"Accept": "application/json"})


class OrdersClient(HTTPClient):
    def get_order_api(self, order_id: int) -> httpx.Response:
        return self.get(f"/orders/{order_id}")

    def get_order(self, order_id: int) -> Order:
        response = self.get_order_api(order_id)
        response.raise_for_status()
        return Order.model_validate_json(response.content)
