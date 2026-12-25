---
name: go-configure-test-ci
description: "Configure Go test pipelines for Axiom suites, uncached integration runs, Allure or JUnit artifacts and reliable job status."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Configure CI for Go and Axiom

Read the module and workspace, toolchain, build tags, CI filters, service startup and
report paths. Preserve the team's provider and local command contract. Resolve Axiom
and [plugin versions](standards/go/concepts/plugins.md) independently. Keep credentials
in the CI secret store and supply only the required keys.

## Select the intended cases

Separate formatting, vet and focused packages from tests requiring a live service.
In the [example module](examples/go/go.mod), the concept tests can run independently.
The [Users suite](examples/go/projects/users/README.md) needs a ready HTTP and gRPC
server. Bound startup and capture service logs before teardown.

Use [uncached execution](standards/go/integrations/ci.md) for live cases. Inspect verbose
or JSON output for registered methods. A top-level `TestUsers` result can stay green
after a [registration](examples/go/projects/users/tests/users/suite_test.go) disappears.
Check package parallelism, test parallelism and runner scheduling against state ownership.

## Keep the failing verdict

Preserve the Go process status through log pipes, cleanup and reporting. Compare
[attempts](standards/go/concepts/retries.md) with raw results. Give each package or matrix
job an independent output path. Let the [reporter](standards/go/integrations/allure.md)
finish writing before aggregation. Retain sanitized diagnostics even when tests fail.

In a controlled run, distinguish an empty selection, a skipped required case and a failed
assertion. Check each required subtest's final outcome. Verify artifact retention on failure.
Restrict publication to authorized jobs and keep write credentials out of untrusted runs.
Report local checks and observed CI outcomes separately.
