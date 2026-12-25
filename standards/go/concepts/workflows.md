# Who coordinates dependent calls?

A workflow is justified when the sequence itself contains a reusable decision. A single
`GetMe` call can stay in the case. Opening a cart and submitting exactly that cart is a useful
boundary when several tests need a completed purchase.

[go/concepts/workflows/checkout.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/workflows/checkout.go#L17-L20)

```go
type ShopClient interface {
	CreateCart(ctx context.Context, sku string) (Cart, error)
	Submit(ctx context.Context, cartID string) (Order, error)
}
```

## Preserve context and the original error

The [checkout implementation][checkout] passes the
caller’s context to both calls. On success it uses the returned cart ID. On failure it wraps
the cause at the operation that failed. The caller can still classify a timeout through
[error unwrapping][error-handling].

A workflow preparing a purchase can return a domain result. A test targeting the original cart
response may need raw evidence. Keep that operation visible in the case instead of burying it
under an automatically successful checkout.

## Handle partial progress deliberately

| Last reliable fact                              | What the workflow can do                                   | What the caller still needs                                      |
| ----------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------- |
| Cart creation returned an error and no known ID | Stop before submission                                     | The original cause and any available request identity            |
| Cart created, submission refused                | Surface the refusal or a typed domain result               | A way to release or inspect the cart                             |
| Submission timed out after dispatch             | Preserve the cart identity and indicate an unknown outcome | A supported lookup before deciding whether another write is safe |
| Order created                                   | Return the new order                                       | Independent checks on the order and cart relationship            |

The small example has no external resources to reclaim. If an integration introduces real
carts, choose the release point before reusing its signature. A workflow that only returns an
order and an error needs some other way to transfer the cart handle on failure. A fixture can
supply a tracked creator, or an explicit preparation step can return the cart to the scenario
before submission.

Keep assertions on a rejected submission outside a convenience workflow that requires every
step to succeed. The rejection case may need both the original protocol details and the
persisted cart.

## Inspect the trace

The [workflow tests][workflows-guide] compare the submitted
IDs and the returned order. A stub that always returns a plausible order cannot hide a
submission using the wrong cart. When creation fails, assert that the submission list remains
empty. A check that only expects a timeout would miss an extra write followed by the same
error.

If created carts require deletion, arrange cleanup as soon as the ID is available. A caller
receiving only the final order may never see a cart abandoned on the second call. See
[partial setup][fixtures].

[checkout]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/workflows/checkout.go
[error-handling]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/conventions/error-handling.md
[workflows-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/workflows/README.md
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/fixtures.md
