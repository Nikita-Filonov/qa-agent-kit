# Configure test CI

Use `go-configure-test-ci`.

Update [CI job] to run [Go packages and required Axiom cases] uncached. Preserve build
tags and module versions. Check service readiness and verify the required subtests ran.
Preserve the Go exit code and retain sanitized diagnostics on failure. Report what ran
locally and what still needs a pipeline run.
