---
name: qa-analyze-project
description: "Map an existing test suite before extending it. Trace discovery, fixtures, execution, checks and the commands that select a case."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Map a test project

For a proposed change, start with the closest scenario. For a repository audit, list the
independent test roots and trace one case per distinct runner or selection mechanism.
Keep discovery read-only.

## Trace each execution path

1. Read repository instructions, dependency pins, runner configuration and any CI job.
   Record its working directory, filters, services and required environment keys. Omit values
   that could expose credentials. Without CI, use the documented local command.
2. Follow [test discovery](standards/base/quality/discovery.md) to a concrete case ID.
   A file in the test tree can be absent from the run. Compare the
   [Orders marker selection](examples/python/projects/orders/pytest.ini) with explicit
   [Users registration](examples/go/projects/users/tests/users/suite_test.go).
3. Follow one input through preparation, the client or page, the action and the check.
   Identify who owns each mutable resource and what releases it after partial setup.
   Mark which dependencies are live, simulated or bypassed.
4. Find the requirement that justifies the expected value. If the scenario fails, locate
   the [first missing observation](standards/base/quality/debugging.md) before classifying it.

## Hand off the extension point

Give the relevant paths and symbols in execution order. Flag missing cases and conflicting
conventions. For a requested change, name the smallest extension and its verification
command. For a shared parameter, trace
[every consumer](standards/base/quality/add-scenario.md#check-who-inherits-the-change).

Separate commands confirmed by execution from commands inferred from configuration.
Flag prerequisites and shared writes before suggesting a run.
