---
rules:
  - Keep mutable case data in attempt-scoped fixtures.
  - Release resources still owned by the fixture constructor when it returns an error.
---

# Where is the first safe cleanup point?

A fixture supplies a prepared value to one attempt. Axiom v1.26.0 resolves it lazily by name.
Two successful reads of the same fixture in that attempt share the result. A second user
requires a second identity, even if the preparation steps are identical.

## Choose a definition and a registration point

Keep the type, registry name and constructor together when they have one owner. In
[Users][accounts] that declaration occupies
one line.

[go/projects/users/fixtures/accounts.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go#L19-L19)

```go
var Account = axiom.DefineFixture("users.account", registerAccount)
```

The [domain runner][suite] registers the
definition through `WithRunnerFixtures`. Registration makes a dependency available. A call to
`Account.Get(cfg)` starts construction if this attempt has no successful result yet. A suite
with only public cases can omit that dependency entirely.

| Need                                                                    | Axiom v1.26.0 option                                         | Check                                                 |
| ----------------------------------------------------------------------- | ------------------------------------------------------------ | ----------------------------------------------------- |
| One known constructor                                                   | `DefineFixture` and `WithRunnerFixtures`                     | The caller uses the same definition for lookup        |
| Consumer knows the type and key, composition selects the implementation | `NewFixtureKey` with `WithRunnerFixtureKey`                  | Every composition path supplies the required type     |
| One case replaces the runner's setup                                    | `WithCaseFixtures` with the same name                        | Other cases still resolve the original definition     |
| One selected variant per case                                           | `DefineParamFixture` with a runner default or case selection | The selected value is visible at the case declaration |
| Two variants in the same attempt                                        | Separate definitions with distinct names                     | IDs, credentials and releases are independent         |

Typed and string lookups share the same registry. Two variables of different Go types with the
same fixture name do not create two independent slots. Include enough domain information in a
shared name to avoid accidental overrides. Avoid a second string constant and a getter when
the definition already describes both.

## Count acquisitions before reading teardown

Trace [the successful rename][rename-test]
in call order.

| First access            | New work                                          | Already available                                |
| ----------------------- | ------------------------------------------------- | ------------------------------------------------ |
| `tools.User()`          | Register an account and record its ID             | Runner configuration and transport can be reused |
| `tools.HTTPUsers()`     | Log in and create an authenticated HTTP client    | Registration from the first call                 |
| `tools.GRPCUsers()`     | Create a gRPC client carrying the same credential | The token and the registered account             |
| A second `tools.User()` | None                                              | The original account data                        |

Resolving the HTTP client first changes the call stack. Its constructor requests the token,
which requests the account. The expected counts stay at one registration and one login per
successful attempt. Look for duplicate constructors, distinct names or a second config if the
counts change.

The cached account contains setup data. It does not track changes on the server. After PATCH,
reading `tools.User()` again would just retrieve the setup value. The independent RPC is
essential.

## Follow account creation through a login failure

[go/projects/users/fixtures/accounts.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go#L32-L41)

```go
	registration.User.ID = id
	user := &account{Registration: registration}
	cleanup := func() {
		cfg.Teardown("Delete test account", func() {
			if err := user.delete(cfg); err != nil {
				testallure.T(cfg).Errorf("delete user %s: %v", id, err)
			}
		})
	}
	return user, cleanup, nil
```

The registration call already returned a usable ID. This fixture can now return its value and
cleanup. A separate
[access token fixture][authentication]
resolves that value and performs login. If login fails, the account cleanup is already
registered. Combining creation and login in a single constructor that returns an error before
handing over cleanup can leak the account.

| Failure point                               | Owner and response                                                              |
| ------------------------------------------- | ------------------------------------------------------------------------------- |
| Registration failed before any known effect | Preserve the error. Reconcile if the server may have committed                  |
| Server returned no usable ID                | Fail setup. Never guess which account to delete                                 |
| Login failed after creation                 | Account cleanup can try authentication on a new deadline                        |
| Delete also failed                          | Preserve the setup or case failure and report the remaining identity separately |

A cleanup callback cannot recover a resource it never received. If one constructor must
acquire two values, release the first on every failing return until ownership transfers. An
unconditional deferred release can instead close a successful result before its first use.

## Transfer cleanup exactly once

[go/concepts/fixtures/fixture_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/fixtures/fixture_test.go#L24-L28)

```go
	if err := file.Close(); err != nil {
		cleanup()
		return "", nil, err
	}
	return path, cleanup, nil
```

The [file fixture][fixture-test] owns the path as
soon as creation succeeds. A failed close still leaves a path to remove. The constructor runs
its cleanup on that branch because returning an error prevents Axiom from caching the result
or scheduling the returned callback. On success, the attempt takes over.

By default the attempt runs `AfterTest` while successful fixtures are still available, then
releases fixtures in reverse setup order. Check any configured cleanup policy before relying
on that order. A failed setup may leave a hook without a dependency it normally expects. An
unconditional lookup in the hook can start fresh work and mask the first failure.

Returning a callback schedules cleanup. Calling `cfg.Teardown` executes its body immediately.
Users opens a named step inside the callback and reports errors through `testallure.T(cfg)`.
This gives cleanup its own failure message even when login has already failed the attempt.

The [account delete path][accounts] uses the
token if login completed. If setup never produced a token, it tries login on a separate
context. Each call has its own timeout. An expired token is still nonempty, so this path
will try to use it again. Tests that expire tokens need a separate way to delete the account
or a database that the test run can discard.

## Select another lifetime when needed

- For a reusable connection, see [resources][resources].
- For multiple creations per attempt, see [factories][factories].
- For time-sensitive setup, bind the dependency explicitly through [hooks][hooks].

## Activate a dependency before the trigger

A passive API client can wait until its first call. A reader that snapshots the current end of
a stream must start before the relevant write. A lazy getter inside the final expectation is
too late.

In v1.26.0 a `WithBeforeTest` hook can use `axiom.UseFixtures` to resolve named fixtures in
order. Put it on the narrowest runner or case that needs the observer. If the application
requires a reset first, verify [runner and case hook ordering][hooks]. Starting a goroutine
is insufficient when the consumer still needs assignment. Expose a bounded readiness signal
and wait for it before triggering the operation.

When only one case needs this ordering, an explicit lookup in the case can be easier to
review.

## Verify both lifecycle boundaries

Run the [upload exercise][fixtures-guide] to check reuse and
deletion. For Users, simulate a single login failure after registration. Setup should fail
before the update, and cleanup should log in again and delete the account. If both login
attempts fail, no delete RPC can run. Check the original setup error and the failed
`Delete test account` step in Allure. The step identifies the account left behind. See
[Axiom fixture lifecycle](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/fixture).

[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[authentication]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/authentication.go
[fixture-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/fixtures/fixture_test.go
[resources]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/resources.md
[factories]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/factories.md
[hooks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/hooks.md
[fixtures-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/fixtures/README.md
