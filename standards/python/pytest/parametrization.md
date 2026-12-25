---
rules:
  - Parametrize variants that share actions, observation order and cleanup. Give each a meaningful ID.
---

# What makes two variants the same test?

Use a parameter when the operation, observation order and cleanup remain the same. Name a case
for the decision it changes. Split the test if a flag changes the sequence of writes or
requires a different observer.

## A refusal matrix

[python/projects/checkout/tests/checkout/test_quote.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/tests/checkout/test_quote.py#L30-L44)

```python
    @pytest.mark.parametrize("case", PRICING_ERRORS, ids=attrgetter("failure.value"))
    @allure.title("Pricing failure maps to a public error [{param_id}]")
    async def test_pricing_error(
        self,
        checkout_client: CheckoutClient,
        pricing: PricingStub,
        case: PricingErrorCase,
    ) -> None:
        request = QuoteRequest(sku="TEA-42", quantity=1)
        pricing.fail_with(case.failure)

        response = await checkout_client.quote_api(request)

        assert_http_error(response, case.status, case.detail)
        assert_price_lookup(pricing, request.sku)
```

A single [pricing case][pricing] keeps
the upstream behavior, status and public detail together. Several failures map to 502. Their
IDs describe the cause so a failing timeout remains distinguishable from a malformed price.

## Choose who varies

A test parameter suits a single method’s examples. A fixture parameter suits setup shared by
several tests. [Orders][products] feeds
the same stock cases into multiple checks. The
[replay method][test-reservation-idempotency]
supplies just the reserved row directly and varies event identity separately. Otherwise it
could inherit rejected orders where no debit is expected.

Check the
[effect of one extra stock row][add-scenario]
before introducing another axis. A new input that matters only to replay belongs with its two
event variants. Adding it to `STOCK_CASES` would expand three other tests without exercising
replay. Reuse immutable case values. Pytest passes parameter objects through to tests, so a
mutation can affect later consumers. Build fresh mutable requests for each invocation. Use
explicit IDs that survive regenerated data. See
[pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html).

[pricing]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/testdata/pricing.py
[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[add-scenario]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/add-scenario.md#check-who-inherits-the-change
