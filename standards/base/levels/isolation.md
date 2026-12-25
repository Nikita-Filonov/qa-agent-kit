# Exercise the real decision with a controlled dependency

For a checkout quote, the interesting behavior may be the handling of a broken pricing reply.
Running the real pricing service makes a malformed response hard to arrange. Replace the
outgoing transport and keep the checkout handler, request validation, serialization and error
mapping in the path.

## Choose the substitution point

The [checkout fixture][checkout] builds
an HTTPX client for pricing and injects it into the application. A second client drives that
application in process. Stubbing the quote method itself would bypass the behavior being
tested.

| Input       | Controlled behavior       | Evidence                                   |
| ----------- | ------------------------- | ------------------------------------------ |
| Three units | Price 125 cents           | Total 375 and exactly one GET for that SKU |
| Valid item  | Price encoded as a string | Public pricing failure and one lookup      |
| Zero units  | No reply needed           | Quantity validation error and no lookup    |

The type of the price matters here because the
[application][app] requires a strict integer. A
different service might accept the string. Derive the rule from its contract.

## Pin down the destination

[python/projects/checkout/assertions/checkout.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/assertions/checkout.py#L20-L25)

```python
@allure.step("Verify one price lookup for {sku}")
def assert_price_lookup(pricing: PricingStub, sku: str) -> None:
    assert_equal(len(pricing.lookups), 1, "price requests")
    request = pricing.lookups[0]
    assert_equal(request.method, "GET", "price lookup method")
    assert_equal(str(request.url), f"{pricing.url}/prices/{sku}", "price lookup URL")
```

A double that accepts every URL can answer the right request on the wrong host. In this
example the recorded URL includes the destination and SKU. When the application can choose
between two providers, use distinct listeners or record the host and route at the point of
dispatch. Change just the destination and verify that the check catches it. Comparing a path
after a proxy rewrites the host can no longer prove where the application sent the request.

## Decide when counting is complete

The [Checkout handler][app] awaits the pricing
call before it returns. Its
[stub][pricing] records an attempt even if
it raises. A completed response is a useful end point for counting calls by this handler.

Now consider a service that schedules a retry on a background worker. The test sees one
request and a 200. It checks the journal, clears the mock, and a second request arrives during
the next test. Both the passing count and the following failure are misleading.

| Operation model                  | End observation when                                   | Release order                                             |
| -------------------------------- | ------------------------------------------------------ | --------------------------------------------------------- |
| All calls awaited by the handler | The handler finished its work                          | Check the retained calls, then release the stub           |
| Owned background worker          | The relevant job completed and in-flight calls drained | Stop new work, drain with a deadline, inspect, then reset |
| Shared asynchronous service      | A correlated terminal signal covers this operation     | Read only the case's journal and remove only its rules    |

If the worker can still produce traffic, keep its dependency available. A silent interval only
supports a claim about that interval. When the test cannot isolate a reset, allocate a
separate instance per worker or serialize the complete operation through cleanup.

## Check for accidental passes

Checkout rejects zero quantity before the handler runs. Keep the recorded calls visible even
if a pricing request fails. A regression that moves validation after a lookup and catches its
error can still produce the expected HTTP response. The empty journal is what rules out that
extra request.

When using a real external mock server, configure its namespace and verify unexpected calls
for this test only. For in-process doubles an instance per case is often simpler. See
[mock ownership][mocking].

[checkout]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/fixtures/checkout.py
[app]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/app.py
[pricing]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/mocks/pricing.py
[mocking]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/principles/mocking.md
