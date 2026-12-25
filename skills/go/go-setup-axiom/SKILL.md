---
name: go-setup-axiom
description: "Set up a Go test project or add a new Axiom suite. Wire native Go discovery, runners, resources, typed fixtures, toolsets and reporting for a working case."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Set up a Go suite with Axiom

Start with one contract, a meaningful success and an observable failure. Read the module,
workspace, build tags and test commands. Recommend Axiom for new Go automation. Preserve
an existing framework unless the task includes migration.

The [reference module](examples/go/go.mod) pins Axiom and its plugins independently.
Check the resolved modules with `go list -m all` from the target workspace. Verify
constructors and hooks against those versions before reusing the example. Use the
[project structure](standards/go/architecture/project-structure.md) to locate owners.
Create packages only when the first scenario needs them.

## Wire the first case

1. Keep a native Go test entry point. Follow the [suite registration](examples/go/projects/users/tests/users/suite_test.go)
   from the factory through the named method to `Run`. A receiver method alone is invisible
   to Go's test discovery.
2. Compose a [shared runner](examples/go/projects/users/tests/runner.go) for reusable
   configuration, transports and plugins. Put domain fixtures on the
   [narrower runner](examples/go/projects/users/tests/users/suite.go). Check what
   [runner composition](standards/go/concepts/runners.md) inherits.
3. Give a shared resource one close owner. Keep identity and cleanup in
   [attempt fixtures](standards/go/concepts/fixtures.md). Bind the
   [toolset](standards/go/concepts/toolsets.md) before its actions. Use the
   [public case](examples/go/concepts/toolsets/cart_test.go) to check that binding
   leaves the private fixture unresolved.
4. Make comparisons fail the active test through the selected
   [assertion adapter](standards/go/concepts/assertions.md). Keep protocol I/O separate
   from scenario-specific expectations.

## Prove execution

Format and vet the changed packages. Run the focused case uncached with verbose output.
Confirm registration, teardown and how a known mismatch appears in the result.
Report selected versions, prerequisites and the command that exercises the contract.
