---
name: qa-debug-tests
description: "Diagnose a failing or flaky automated test from a traceback, CI run or intermittent symptom. Isolate the first divergence and verify a requested fix."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Diagnose a failed test

Preserve the failing command, case ID, attempt, seed, worker, service version and sanitized
artifacts before another run replaces them. Separate collection, setup, action, observation,
assertion and teardown. Start with the earliest divergence.

## Choose a discriminating check

Use the [debugging guide](standards/base/quality/debugging.md) for competing explanations.

- **Missing case.** Compare selection with the executed IDs and
  [raw report results](standards/base/quality/reporting.md). Check registration and filters.
- **Intermittent state.** Keep inputs fixed. Compare the case alone, after its usual
  predecessor and with its original worker count. Trace shared identities and cleanup.
- **Timeout.** Check whether the observer was ready, the action occurred and the matching
  outcome arrived. In the [event reader](examples/python/projects/orders/workflows/events.py),
  the first match ends the wait. Compare the skipped count and final positions with
  [starting offsets](examples/python/projects/orders/clients/kafka/consumer.py) and evidence
  of publication on the same topic and partition. Check the key and payload ID separately.
- **Wrong value.** Trace the expectation back to the requirement. Check whether setup
  created the intended state before attributing a mismatch to the product.

## Verify the diagnosis

Change one condition per probe. When a fix is requested, patch the responsible layer
and repeat the original selection under the failing conditions. Confirm related checks
and teardown. Keep retries, skips and relaxed assertions out of the fix.

Report the cause supported by the evidence, remaining alternatives, commands and individual
outcomes. A passing rerun alone leaves the original failure unexplained.
