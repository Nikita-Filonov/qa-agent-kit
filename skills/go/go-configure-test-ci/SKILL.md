---
name: go-configure-test-ci
description: "Configure Go test CI around Axiom, compatible plugins, uncached suite execution and retained Allure/JUnit diagnostics without masking failures."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Configure Axiom test CI

Read the actual module and workspace files, toolchain, Axiom/plugin versions, local task
commands, build tags, environment startup and report configuration. Preserve the current
CI provider. Use the module's Go requirement rather than an old README's minimum version.
For reporting decisions, read [plugins and output](references/reporting.md).

## Keep the local execution contract

Use native `go test` and the existing Axiom suite entry points. Install the declared public
modules reproducibly, with `go.sum`; keep private dependency access in the project's secret
configuration. Do not add corporate module paths or local `replace` directives to a reusable
public template. Axiom plugins are separate modules, so check compatibility independently.

Separate environment-independent checks from service-dependent suites. Start every process
needed for the selected contract, then wait for bounded readiness. Run integration suites
with `-count=1` so cached successes cannot substitute for a fresh service observation.

Treat `-p` (package concurrency), `-parallel` (parallel tests), Axiom suite/runner concurrency
and external worker isolation as separate controls. Preserve serial execution when state
is shared. Use `-race` when the environment supports it and the check addresses concurrency.

## Preserve execution and evidence

Keep the test command's exit status through log pipelines and report generation. Upload
logs/results after failures with unique paths for parallel jobs. Raw report generation does
not authorize public report publication. Avoid retrying a failed suite into a green status;
verify the installed Axiom attempt semantics.

Validate YAML and run equivalent local commands. Check discovery of registered suite cases,
not just the top-level test function. Exercise a deliberate assertion failure and confirm
that it remains a failed job with useful evidence. Record actual CI execution separately
from local validation and list required configuration by key, never secret value.
