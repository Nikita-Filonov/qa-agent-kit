# Control a dependency through its real transport boundary

A pricing dependency can reject an SKU, return malformed JSON data or fail to reply. These are
different adapter paths even when the same public error reaches the caller. Use a fresh double
per case with an explicit response and an inspectable request history.

[python/projects/checkout/fixtures/checkout.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/fixtures/checkout.py#L16-L25)

```python
@pytest.fixture
async def checkout_client(pricing: PricingStub) -> AsyncIterator[CheckoutClient]:
    async with AsyncClient(
        base_url=pricing.url, transport=MockTransport(pricing.handle)
    ) as upstream:
        app = create_app(upstream)
        async with AsyncClient(
            base_url="https://checkout.example", transport=ASGITransport(app=app)
        ) as http:
            yield CheckoutClient(http)
```

`ASGITransport` runs the checkout application. `MockTransport` controls only pricing. Closing
the checkout client before its upstream preserves ownership. If the app depends on startup or
shutdown hooks, manage the ASGI lifespan explicitly. See
[HTTPX transports](https://www.python-httpx.org/advanced/transports/).

## Inspect the interaction separately

The [stub][pricing] records the request
before choosing a reply or raising a timeout. This allows a rejected response and a failed
connection to prove which URL was attempted. The malformed-price case returns a string in an
otherwise valid object. An invalid JSON document would exercise a different failure path.

Check the method, resource and number of calls when the contract cares. A response-only check
can miss a duplicate GET to the same URL. The
[mock exercise][mocks-guide] also rejects any lookup for
an invalid cart.

## Browser variation

A route handler may need mutable state across POST, DELETE and subsequent GET calls. Keep that
state scoped to the page. Compare the resulting UI against the expected case inputs, including
the vanished ID. See [Tasks API][tasks]
and [browser routing][browser-lifecycle].

[pricing]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/mocks/pricing.py
[mocks-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/mocks/README.md
[tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/mocks/tasks.py
[browser-lifecycle]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/browser-lifecycle.md
