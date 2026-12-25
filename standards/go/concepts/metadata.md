# How will the same case be identified tomorrow?

A Go entry point, registered suite method, case ID and report title serve different consumers.
Preserve the path used for selection and the identifier used for history when moving code.
Record intentional changes in the migration.

## Read one identity end to end

The [base runner][runner] adds the Profiles epic
and regression tag. The
[domain runner][suite] contributes Users
and a protocol suite. The
[rename declaration][rename-test] adds a
case ID, readable outcome and story. Only the accepted variant adds smoke.

A tag is metadata until a runner extension or command interprets it. A native `go test -run`
expression matches the test name path. Verify the filter with an included and an excluded
sibling.

## Keep variants distinct

For a table, use a stable business label such as “empty first name”. A row index changes after
sorting. Put random IDs in controlled diagnostics. Avoid credentials in metadata, report
parameters and assertion text.

In the [metadata exercise][runners-guide], `Submit order`
receives both `regression` and `smoke`. The `Cancel order` sibling expects only `regression`.
Promoting `smoke` to the runner breaks the sibling even though the submission case still has
every intended tag. Compare reported history for the same case across two account IDs to
detect accidental use of dynamic data as identity. See
[Axiom metadata](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/meta).

[runner]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go
[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[runners-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/runners/README.md
