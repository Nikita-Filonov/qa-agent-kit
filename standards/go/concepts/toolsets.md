---
rules:
  - Bind toolsets before their actions. Resolve expensive fixtures only for cases that use them.
---

# What work does binding a toolset start?

A toolset exposes typed capabilities for a suite. Binding constructs the bundle for this
attempt. Every fixture resolved inside the constructor therefore becomes part of the setup
cost and failure surface of every bound case.

## Read the constructor and first lookup together

[go/projects/users/tests/users/suite_tools.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go#L27-L37)

```go
func (t suiteTools) User() models.User {
	return fixtures.Account.Get(t.cfg).User
}

func (t suiteTools) HTTPUsers() httpclients.UsersClient {
	return fixtures.PrivateHTTPUsers.Get(t.cfg)
}

func (t suiteTools) GRPCUsers() grpcclients.UsersClient {
	return fixtures.PrivateGRPCUsers.Get(t.cfg)
}
```

The [constructor][suite-tools] stores the
attempt config, a builder and an assertion adapter. Accessing `User()` resolves the account.
Accessing either private client resolves the token, which depends on that same account.
Requesting both clients should not log in twice.

A direct field is appropriate for a cheap required dependency. For an optional service, defer
the first lookup until its consumer asks for it. For an observer that must start before a
write, arrange activation explicitly. A lazy accessor called for the first time during
verification may be too late.

## Follow the value from binding to action

[go/concepts/toolsets/cart_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/toolsets/cart_test.go#L31-L37)

```go
	public := axiom.NewRunner(axiom.WithRunnerHooks(axiom.WithBeforeTest(shop.Bind)))
	private := public.Join(axiom.NewRunner(axiom.WithRunnerFixtures(cart)))

	browse := axiom.NewCase(axiom.WithCaseName("Browsing requires no cart"))
	public.RunCase(t, browse, shop.Action(func(cfg *axiom.Config, tools shopTools) {
		require.Same(cfg.TB(), cfg, tools.cfg)
	}))
```

The [public case][cart-test] uses the bundle without
touching a cart. The joined runner can resolve a cart when its action asks for one. No case
has to pass a placeholder cart to the constructor.

Axiom v1.26.0 stores the built value in [`cfg.Local`][local]. Both `Action` and `Use` look
up that value. `Action` passes the config and tools separately. `Use` passes a config with
tools attached. Choose the adapter already used in the suite. Neither adapter builds a missing
value. A missing binding fails the attempt before the business operation runs.

When debugging an absent dependency, distinguish three points.

1. If the action never starts, check the selected runner, the binding hook and the toolset
   key.
2. If the action starts but the first private lookup fails, check the fixture definitions
   registered on that runner and their prerequisites.
3. If a public case starts logging in, inspect the constructor and hooks for eager resolution.

Use the [suite constructor][suite-tools] to
see which methods can trigger I/O. A bundle stored by value still contains references. Copying
it does not create an independent fixture cache or a second actor.

## Keep the surface small

Expose the capability a scenario needs. A toolset that reproduces a deep directory tree as
chained getters hides the useful calls. Avoid copying the bundle into a local alias. A local
snapshot of the profile before a rejected update does carry meaning.

Use a distinct key for each bundle of the same type. Bind the correct definition before its
action and never retain a previous attempt’s config on a suite receiver. A small case using
one fixture directly may have no need for a toolset.

## Review with a public sibling

In the [cart exercise][toolsets-guide] the public runner
lacks a cart definition. The private runner registers it. An eager lookup in the constructor
makes the public case fail during binding, before it can use even the public operations. Check
the [binding contract](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/toolset) when
upgrading.

[suite-tools]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go
[cart-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/toolsets/cart_test.go
[local]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/local.md
[toolsets-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/toolsets/README.md
