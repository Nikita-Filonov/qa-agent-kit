# How does a failed Go check reach Allure?

The [example module][go] selects Axiom v1.26.0 and testallure
v0.49.0. The plugin writes one result per selected attempt. Registering it on both the
base runner and the case can produce duplicate results.

## Trace a failed comparison

[go/projects/users/assertions/users.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go#L20-L22)

```go
func New(cfg *axiom.Config) Assertion {
	return Assertion{cfg: cfg, check: require.New(testallure.T(cfg))}
}
```

The [runner][runner] installs the plugin. The
assertion constructor binds Testify to the adapter for this attempt. The domain assertion uses
a named Axiom step. This keeps the test failure and the report attached to the same operation.
Preserve the adapter when extracting a shared helper.

Use stable scenario metadata for grouping and short operation names for steps. Keep secrets
out of names and attachments. A full registration struct can include a generated password.
Prefer a projection of safe profile fields.

## Locate the last writable phase

The adapter keeps each selected result open through
[fixture cleanup](https://github.com/Nikita-Filonov/axiom/blob/057adefeed99c268ade1324ee39c4b9a275a6a4d/plugins/testallure/docs/LIFECYCLE.md).
A fixture can attach the ID of an account it failed to delete during cleanup. By the
time a native `testing.T.Cleanup` callback runs, Allure has already written the result.
The Go test can fail while the report stays green.

Use four selected cases on a runner with `testallure.Plugin()`. Give the retry case a stable
case ID and two allowed attempts. Each other case has one attempt.

| Probe                                            | Native Go outcome           | Raw Allure results                           |
| ------------------------------------------------ | --------------------------- | -------------------------------------------- |
| First comparison fails, retry passes             | Failed, then passed subtest | `failed` and `passed` under one `testCaseId` |
| Fixture cleanup calls `testallure.T(cfg).Errorf` | Failed                      | `failed`                                     |
| `cfg.T().Cleanup` calls `cfg.T().Error`          | Failed                      | `passed`                                     |
| Declarative skip                                 | Skipped                     | `skipped`                                    |

That is four cases, five result files and a failing process. A filter exclusion would
contribute no file. Use the [terminal outcome][runtime] to investigate a
failure that arrived after the adapter closed. Keep operations on a single attempt’s step
stack synchronous. Join any background work before the step depending on it returns.

## Inspect the result files

Run [Users][users-guide] uncached with an isolated results
directory or fresh checkout. Match each selected Go subtest to its Allure result using the
operation and variant. For the accepted rename, change only the expected name after the
request is built. Check the native failure, the result status and the actual and expected
names on the HTTP step. Use the [reporting counts][reporting] when
retries produce several results.

Repeat with a failed login after registration. Expect a setup failure and no HTTP update
check. Inspect the `Delete test account` step separately. If login succeeds on the second
try and deletion succeeds, cleanup passes while the test stays failed. If login fails again,
the failed step identifies the remaining account. Keep the native process status even
when the report upload succeeds. See
[testallure v0.49.0](https://pkg.go.dev/github.com/Nikita-Filonov/axiom/plugins/testallure@v0.49.0)
and [CI execution][ci].

[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
[runner]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go
[runtime]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/runtime.md
[users-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/README.md
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/reporting.md
[ci]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/integrations/ci.md
