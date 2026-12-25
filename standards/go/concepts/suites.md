---
rules:
  - Trace each case from its Go test entry point through suite registration to the executed method.
---

# Will Go actually run this method?

Go discovers a top-level test. Axiom executes the methods registered with the suite. A method
may compile, have a well-formed case ID and still never run.

[go/projects/users/tests/users/suite_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_test.go#L9-L19)

```go
func TestUsers(t *testing.T) {
	tests := axiom.NewSuiteFactory(
		t,
		func() *suite { return &suite{} },
		axiom.WithSuiteConfigRunner(runner),
	)

	tests.Test("Rename", (*suite).TestRename)
	tests.Test("RejectEmptyName", (*suite).TestRejectEmptyName)
	tests.Run()
}
```

## Trace a missing method

1. Confirm the directory, package, filename and build constraints include the native entry.
2. Check that the selected suite factory uses the intended runner.
3. Find the method expression passed to `Test` and its registration label.
4. Follow the method to `RunCase`. Compare the displayed case and the intended scenario.
5. Run uncached with verbose output. Confirm both the new path and a sibling.

From the [Go module][go], `go test -count=1 -v ./concepts/suites`
exercises a local suite. For the live example start
[Users][users-guide] before selecting
`go test -count=1 -v -run '^TestUsers$/^Rename$' ./projects/users/tests/users`. A successful
exit with no matching tests is not evidence of execution.

## Choose the receiver and the owner separately

The factory in Users returns a new `suite`. Its registered methods can obtain their own
receiver state. Both still use the configured runner. Keeping a mutable profile on a shared
dependency defeats isolation even if the receiver is fresh.

Use a native Go test when the subject is a pure builder. Use a
[runner directly][runner-test] for cases that need
policy but no suite methods. Group related methods in a factory when shared registration and
dependencies make the entry point easier to inspect. Adding a second suite solely to express a
tag can split resource ownership unnecessarily.

For missing coverage, distinguish the top-level name, registration label and case name. A
`-run` pattern selecting `TestUsers/Rename` reaches the registered method. A filter on an
Allure story belongs to a different selection mechanism. Check the actual nested case in
verbose output.

## Check the registration risk

Remove one registration from a temporary copy of the
[suite exercise][suites-guide]. Observe the absent case
despite a successful process. A name-only top-level listing cannot prove coverage of nested
methods. Keep mutable actor state in [fixtures][fixtures], especially before enabling
parallel suite execution. See
[Axiom suites](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/suite).

[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
[users-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/README.md
[runner-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/runners/runner_test.go
[suites-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/suites/README.md
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/fixtures.md
