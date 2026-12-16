---
name: qa-debug-tests
description: "Diagnose failing or flaky automated tests using reproduction, traces, logs and controlled experiments. Use to identify and fix a test failure without weakening its expectations."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Diagnose failed tests

Capture the exact failing command, test identity, environment and failure phase: collection,
setup, action, assertion or teardown. Read the full relevant traceback and artifacts before
changing code. Redact credentials from any shared evidence.

## Reproduce and classify

Run the smallest relevant test against the permitted environment. Check the required
services and data first. If the failure cannot be reproduced, preserve the available
trace and state what is missing rather than claiming a fix.

Distinguish product defects, incorrect expectations, fixture/data collisions, timing,
configuration and infrastructure failures. Use a concrete hypothesis and a discriminating
check for each iteration. For flaky behavior, record individual outcomes and conditions;
a successful rerun does not explain the original failure.

Inspect resource scopes, shared mutable data, background tasks, event ordering and
parallel workers. Replace arbitrary waits only with a supported readiness condition and
a deadline. Do not increase timeouts, add retries, skip a test or weaken assertions merely
to obtain a green run. A changed requirement needs its own evidence.

## Fix and verify

Make the smallest change at the responsible layer. If a product fix is outside the task,
report the defect and keep the test meaningful. Verify the original failure, related
checks and teardown; use repeated or parallel runs when they address the suspected cause.

Return the cause, evidence, patch, commands and results. Distinguish a reproduced fix
from a mitigation or an unresolved hypothesis. Keep failed-run evidence alongside the
successful run when it helps explain the diagnosis.
