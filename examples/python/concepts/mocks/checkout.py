import httpx


def quote(client: httpx.Client, sku: str, quantity: int) -> int:
    if quantity < 1:
        raise ValueError("Invalid quantity")
    response = client.get(f"/prices/{sku}")
    response.raise_for_status()
    return response.json()["unit_cents"] * quantity
