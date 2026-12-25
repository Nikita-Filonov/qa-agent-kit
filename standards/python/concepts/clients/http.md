# Keep HTTP refusals observable

A client method that always raises on 404 is convenient for a prerequisite and awkward for a
deletion check. Let the endpoint method expose the complete exchange. Offer a success-only
convenience path when there is a real caller for it.

[python/concepts/clients/http/orders.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/http/orders.py#L23-L30)

```python
class OrdersClient(HTTPClient):
    def get_order_api(self, order_id: int) -> httpx.Response:
        return self.get(f"/orders/{order_id}")

    def get_order(self, order_id: int) -> Order:
        response = self.get_order_api(order_id)
        response.raise_for_status()
        return Order.model_validate_json(response.content)
```

## Build the request in one place

The factory owns connection settings, base URL and hooks. The domain client chooses the
method, route and representation. A base transport can handle mechanics shared across
endpoints. Do not calculate expected business values there.

For a partial update, inspect [serialization][schemas] at the boundary. A query
parameter omitted by default, an explicit empty string and a null JSON value cannot be
substituted freely. For malformed payload tests provide a deliberate raw input path so model
validation does not reject the test before the service sees it.

## Observe a failure

| Result                    | What the test should see                        |
| ------------------------- | ----------------------------------------------- |
| 404 with the expected ID  | Original status and contractual detail          |
| 404 from a mistyped route | Different body or unexpected path               |
| 200 with missing fields   | Validation failure on the success model         |
| Connection failure        | Transport exception with safe operation context |

When inspecting bodies in a response hook, account for streaming and sync versus async reads.
[Chat][base] awaits a full response
before attaching synthetic data. A large streamed response needs its own consumption and
release policy.

In the [two client cases][http-guide], moving
`raise_for_status()` into `get_order_api` leaves the happy path green. The missing-order test
now raises `httpx.HTTPStatusError` before its status and body checks. The response remains
available as `error.response`. The change is in the caller's contract. Keep the raising path
in `get_order` when the same client must support both styles. See
[HTTPX hooks](https://www.python-httpx.org/advanced/event-hooks/).

[schemas]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/schemas.md
[base]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/clients/http/base.py
[http-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/http/README.md
