# Can you read a case without opening three fixtures?

A `QuoteCase` names the price, quantity and expected total in cents. Pytest uses the case
name as its ID. Each row drives the same [checkout function](../mocks/checkout.py) through
an in-memory pricing service.

[Example and test](test_quote.py) · [Full project][products]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q test_data
```

**Try it.** Change the quantity in `three-items` without updating its expected total. Only
that case should fail.

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
