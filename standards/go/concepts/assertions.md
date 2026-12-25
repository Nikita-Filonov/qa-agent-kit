---
rules:
  - Use the active test handle for failures. `cfg.Assert` alone emits an event.
  - Keep the reporting adapter attached to assertions inside Allure steps.
---

# Will a failed comparison fail the Go test?

Axiom v1.26.0 can emit an assertion event independently of evaluating a condition. Calling
`cfg.Assert` alone does not establish a failing test. The code responsible for comparison must
signal failure through the active test handle.

[go/concepts/assertions/profile.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/assertions/profile.go#L27-L32)

```go
	a.cfg.Step("Check the updated profile", func() {
		check := require.New(a.cfg.TB())
		check.NoError(err)
		check.Equal(http.StatusOK, response.Status, "update status")
		check.Equal(expected, response.Data.User, "updated profile")
	})
```

In the [focused assertion][assertions-guide],
`require.New(cfg.TB())` uses the current testing handle. The
[Users project][users] passes
`testallure.T(cfg)` to Testify so the failure appears on the active Allure step.
Passing the underlying `cfg.T()` directly can bypass the reporting adapter.

## Order the checks

1. Stop if the operation failed before returning a usable response.
2. Choose the expected status and response branch. Report useful error details for a failed
   success check.
3. Check required message presence before scalar getters can return default values.
4. Compare identity and changed or preserved values against independent inputs.

Use fatal checks for unmet prerequisites. For independent fields, nonfatal differences can be
useful if the result remains safe to inspect. Keep fatal assertions in the test goroutine.
Have workers return structured results.

## Prove the failure path

In the focused case, keep `Grace` and HTTP 200 but return ID `43` for expected ID `42`. The
full profile comparison should expose that ID mismatch. For a transport error with an empty
result, the first diagnostic should describe the error. A missing-ID failure would send the
investigation to the wrong layer. Check the [step boundary][steps] and the handle used by
the assertion. See
[Axiom assertions](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/assert) and
[Allure][allure].

[assertions-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/assertions/README.md
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go
[steps]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/steps.md
[allure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/integrations/allure.md
