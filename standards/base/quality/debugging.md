---
rules:
  - Capture the failing command, case and sanitized evidence before retrying. Investigate flaky results.
---

# Find the first divergence in a failed run

Preserve the original command, selected case ID, environment, seed and attempt. Retain
sanitized evidence before retry or cleanup destroys it. Establish that the intended case ran
and the action was actually reached.

## A stock decision timed out

| Last known fact                      | Inspect next                                                                          |
| ------------------------------------ | ------------------------------------------------------------------------------------- |
| No delivery report                   | Producer callback, deadline and destination                                           |
| Delivery acknowledged                | Observer start positions and actual topic partitions                                  |
| Unrelated records only               | Correlation key, payload ID and environment                                           |
| Correct ID on the rejection topic    | Whether the reader discarded an unexpected outcome                                    |
| Group advanced, state did not change | Check key and payload validation, skipped records, commit timing and read consistency |

Follow the [actual reader][events]. A
healthy stream of unrelated traffic must not extend the observation deadline. Capture offsets
and IDs before concluding that the broker dropped a message.

## Same timeout, different failures

Two consumers can both report “no decision for order A.” Compare the evidence on the same
topic and partition before changing the timeout.

| Observation                                                       | Hypothesis to test                                                 | Next check                                              |
| ----------------------------------------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------- |
| Observer starts at 45, a matching record exists at 44             | The reader was activated too late                                  | Trace when assignment completed relative to publication |
| Observer starts at 41 and advances past 44 while skipping records | The matcher, schema or target identity differs                     | Compare the key and payload ID independently            |
| Input group passed the delivery but no reservation exists         | The input was skipped or the read targets a different environment  | Check validation logs and endpoint identity             |
| Reservation exists, no decision was observed                      | The write and visibility of its output occurred at different times | Trace the published event and output reader separately  |

A group commit for an input topic says nothing about the position of a test reader on an
output topic. Include the group, topic, partition and next offset beside every position in the
investigation.

## Change one variable

Read the same order again. A new order gets a new ID and may land on a different partition.

If the failure only occurs in a suite, run the failing test alone and then immediately after
its usual predecessor. Keep the worker count fixed. Document the smallest reproduction.
When a fix is in scope, add a [regression case][add-scenario] for any uncovered risk.

[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/events.py
[add-scenario]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/add-scenario.md
