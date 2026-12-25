---
rules:
  - Preserve the underlying error and expose protocol failures that a negative case needs to inspect.
---

# Which layer decides that an error fails the test?

An HTTP 422 can be the desired response. A gRPC status can be the subject of a refusal test. A
setup failure may leave a real account behind. Distinguish the owner of the decision before
calling a fatal assertion.

| Source        | What should travel upward                           |
| ------------- | --------------------------------------------------- |
| Transport     | Operation result or the original I/O error          |
| Domain client | Full typed result and a transport or decoding error |
| Preparation   | Contextual error identifying the failed dependency  |
| Scenario      | Decision about the expected status and side effects |
| Cleanup       | A separate diagnostic with a safe resource handle   |

## Keep the underlying cause

[go/concepts/workflows/checkout.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/workflows/checkout.go#L27-L36)

```go
	cart, err := c.Client.CreateCart(ctx, sku)
	if err != nil {
		return Order{}, fmt.Errorf("create cart for %s: %w", sku, err)
	}

	order, err := c.Client.Submit(ctx, cart.ID)
	if err != nil {
		return Order{}, fmt.Errorf("submit cart %s: %w", cart.ID, err)
	}
	return order, nil
```

Wrapping with `%w` lets the
[failure test][checkout-test] use `errors.Is`. The
workflow stops on a failed cart and preserves the failed operation. If the first call times
out after creating state, investigate reconciliation before repeating it.

An Axiom setup function that returns an error before transferring cleanup must release
anything it already owns. Splitting account creation and login into separate fixtures changes
when cleanup becomes registered. See [fixture failure][fixtures].

A nonfatal diagnostic can preserve later cleanup work. A prerequisite failure must stop
dependent reads. Keep fatal assertions on the test goroutine. Return errors from workers for
the owning test to evaluate. See [Go testing](https://pkg.go.dev/testing).

[checkout-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/workflows/checkout_test.go
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/fixtures.md
