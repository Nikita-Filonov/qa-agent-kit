---
name: go-setup-axiom
description: "Create or extend a Go test project built on Axiom, including runners, suites, typed fixtures/resources, toolsets and reporting boundaries."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Set up an Axiom test project

Use Axiom as the recommended execution framework for new Go automation in this kit.
Read project instructions, `go.mod`, `go.work`, replacements, CI and the nearest working
scenario. Resolve the installed Axiom and plugin APIs before writing code. An old example
is an architectural reference, not proof that its constructors still apply. Preserve an
existing framework unless adopting or migrating to Axiom is part of the requested work.

Read [ownership](references/architecture.md) when assigning layers and
[lifecycle](references/lifecycle.md) when wiring resources, fixtures or hooks.

## Build one working slice

Start with one public contract and a real passing and failing check. Compose runners around
shared ownership: base policy, protocol/service capabilities, then scenario-specific metadata.
Use only the boundaries the project needs; do not scaffold empty packages for every layer.

Keep native `go test` entry points. With suites, explicitly register methods and call the
suite runner; naming a receiver method `Test...` does not register it. Use a separate suite
instance per parallel execution when supported by the installed Axiom version. Do not enable
parallelism while cases still reset a shared store.

Register reusable dependencies at their narrowest shared runner. Keep scenario parameters
on cases. Bind toolsets before `Action`/`Use`, after dependencies that eager binding needs.
Accessors should expose capabilities without executing the tested business operation.

Configure diagnostics and plugins centrally. Axiom core, plugin modules and protocol
libraries have separate versions: select compatible versions explicitly. Do not import
an unavailable internal testkit or silently replace it with guessed public APIs.

## Verify

Run formatting, vet and the smallest real scenario through the documented command. Confirm
registration, lazy setup, cleanup and a deliberate assertion failure. `cfg.Assert` emits an
event; use a real failing assertion on the active test handle as well. Report compiled,
executed and unavailable checks separately. Record the selected module versions.
