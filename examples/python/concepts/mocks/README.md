# How do you prove pricing was called exactly once?

[Checkout](checkout.py) makes a real HTTPX request through a mock transport. The test
inspects its method and URL independently of the total. A bad quantity must produce zero
calls.

[Implementation](checkout.py) · [Test](test_pricing.py) · [Full project][pricing]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q mocks
```

**Try it.** Duplicate the lookup and keep the second result. The total still matches, but
the call count fails.

[pricing]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/mocks/pricing.py
