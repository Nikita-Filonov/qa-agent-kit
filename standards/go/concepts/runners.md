---
rules:
  - Register dependencies on the narrowest runner that owns their lifetime.
---

# Which runner should register a dependency?

A runner describes an execution boundary. Choose the parent test, suite or package that owns
that boundary before deciding which settings to share. Follow the resolved
[Axiom runner contract](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/runner) if
the project selects another version.

## Trace effective configuration

[go/projects/users/tests/users/suite.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go#L12-L21)

```go
var runner = tests.Runner.Join(axiom.NewRunner(
	axiom.WithRunnerMeta(axiom.WithMetaFeature("Users"), axiom.WithMetaSuite("HTTP and gRPC")),
	axiom.WithRunnerFixtures(
		fixtures.Account,
		fixtures.AccessToken,
		fixtures.PrivateHTTPUsers,
		fixtures.PrivateGRPCUsers,
	),
	axiom.WithRunnerHooks(axiom.WithBeforeTest(suiteToolset.Bind)),
))
```

The [base runner][runner] supplies shared
metadata, two report plugins and resource definitions. The Users runner adds its own
capabilities. Registering a fixture makes it available. The [toolset][toolsets] determines
whether the bind hook also performs setup.

| Choice                                               | Place it here                          |
| ---------------------------------------------------- | -------------------------------------- |
| Common diagnostics for every registered package case | Shared runner                          |
| Account lifecycle used by this service               | Domain runner                          |
| Only this case needs a special input                 | Case or parameterized fixture          |
| Only this actor needs a private client               | First accessor or explicit preparation |

## Read the merge one field at a time

In the [metadata exercise][runners-guide] the base runner
sets the epic and regression tag. A domain runner adds the feature. One case adds smoke. Its
sibling must still have only the regression tag.

[go/concepts/runners/runner_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/runners/runner_test.go#L20-L28)

```go
	orders.RunCase(t, smoke, func(cfg *axiom.Config) {
		require.Equal(cfg.TB(), "Shop", cfg.Meta.Epic)
		require.Equal(cfg.TB(), "Orders", cfg.Meta.Feature)
		require.ElementsMatch(cfg.TB(), []string{"regression", "smoke"}, cfg.Meta.Tags)
	})

	orders.RunCase(t, axiom.NewCase(axiom.WithCaseName("Cancel order")), func(cfg *axiom.Config) {
		require.Equal(cfg.TB(), []string{"regression"}, cfg.Meta.Tags)
	})
```

Tags accumulate in this example. Check each remaining field according to its own merge policy.

| Change in the overlay                 | What to verify on the composed runner                                                                |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Additional hooks and plugins          | Base callbacks run before the added ones in their registration order. Look for duplicate setup       |
| Same fixture name                     | The overlay replaces the base definition. Resolve the actor on a fresh attempt                       |
| A new Raw context                     | Inspect RPC, DB and MQ individually. The overlay may already contain normalized [channels][contexts] |
| A resource definition after first use | Inspect cached values and copied cleanup registrations under the [join policy][resources]            |

## Choose a single finish boundary

For `runner.RunCase(t, ...)` under a common parent, the runner lifecycle belongs to that
parent unless an outer owner manages it. The
[store example][store-test] checks removal after
that parent finishes. Reusing an unmanaged package variable across two top-level tests lets
the first owner finish while the next still needs the resource.

The [Users suite][suite-test] supplies the
runner to its suite factory. If independent top-level tests in one package must share one
runner, use [RunPackage](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/package)
from `TestMain` and return the status through `os.Exit(axiom.RunPackage(m, runner))`. The
tests must use that same runner. A second runner joined inside a test has its own lifecycle.

Count physical opens and releases with the parent, the suite or the whole package selected. A
successful single-case run can hide premature release between siblings.

[runner]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go
[toolsets]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/toolsets.md
[runners-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/runners/README.md
[contexts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/contexts.md
[resources]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/resources.md#join-before-opening
[store-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/resources/store_test.go
[suite-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_test.go
