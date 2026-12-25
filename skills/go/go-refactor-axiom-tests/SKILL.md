---
name: go-refactor-axiom-tests
description: "Migrate existing Go tests to Axiom or restructure an Axiom suite while preserving case registration, assertion behavior, resource lifetimes and reporting."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Refactor an Axiom suite

Agree on the scope from the request. Trace one affected case from native entry point to
cleanup. Check `go.mod`, workspace overrides and plugin versions before changing APIs.
Keep dependency upgrades and unrelated suites out of a structural refactor.

## Record what must survive

Use the [behavior comparison](standards/base/quality/refactoring.md). Capture selected
IDs, tags, input variants, mutation count, response checks, observations, teardown and
report status. Include a refusal or partial setup failure. Run the baseline uncached.

## Move one responsibility at a time

- Trace [registration](standards/go/concepts/suites.md) separately from method names.
  Preserve filters, disabled cases and the intended runner. During migration, check
  that old and new entry points cannot both execute the same mutation.
- Follow the [Users toolset](examples/go/projects/users/tests/users/suite_tools.go).
  Access capabilities directly. Preserve lazy lookup when moving fixture resolution
  into or out of the constructor. Check [binding](standards/go/concepts/toolsets.md)
  against reset and preparation hooks.
- Keep attempt data out of shared resources. Compare [retry lifetimes](standards/go/concepts/retries.md)
  and cleanup after failed acquisition. Retain the existing concurrency guarantees.
- Trace each [domain assertion](examples/go/projects/users/assertions/users.go)
  to the [active test handle](standards/go/concepts/assertions.md). Preserve its reporting
  adapter and failure condition.
  An emitted `cfg.Assert` event alone cannot reject an incorrect value.

## Compare the runs

Run `gofmt`, `go vet` and the affected packages with `go test -count=1 -v`. Compare
registered subtests and observable checks with the baseline. Check the failure path
of a changed helper in a controlled test. If reporting is enabled, inspect the raw result
for both the original failure and any cleanup failure. Report callers still on the old path.
