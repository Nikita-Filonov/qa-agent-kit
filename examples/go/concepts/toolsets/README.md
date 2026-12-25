# Can a public case bind tools without creating a cart?

`newShopTools` holds the current config. Only `Cart()` resolves the fixture. The public
runner has no cart definition. Its private variant registers one and reuses the cart
across two calls.

[Example and test](cart_test.go) · [Full project][suite-tools]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./toolsets
```

**Try it.** Call `cart.Get(cfg)` in `newShopTools`. The public case now requests an
unregistered fixture.

[suite-tools]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go
