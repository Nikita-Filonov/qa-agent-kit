# Which suite methods will actually run?

`NewSuiteFactory` constructs the suite. Two explicit registrations exercise distinct
[patch variants](../builders/patch.go). Each method owns a stable case ID and runs its own
Axiom case.

[Example and test](patch_test.go) · [Full project][suite-test]

Run from `examples/go/concepts` with the Go version in [go.mod](../../go.mod).

```bash
go test -count=1 -v ./suites
```

**Try it.** Remove the Disable registration and run with `-v`. Go can still report
success. Check which scenario vanished from the output.

[suite-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_test.go
