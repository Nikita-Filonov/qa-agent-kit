# Checkout · isolated HTTP tests

[Quote tests](tests/checkout/test_quote.py) exercise the [FastAPI handler](app.py)
through HTTPX. The [fixtures](fixtures/checkout.py) replace only the outgoing pricing
transport with a [pricing stub](mocks/pricing.py). A timeout, a malformed price
and a service outage all produce 502. An unknown product returns 404. Invalid quantity
returns 422 without a lookup.

```bash
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt python -m pytest -q
```

Based on [isolation-api-tests](https://github.com/Nikita-Filonov/isolation-api-tests).
