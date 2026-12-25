---
rules:
  - After edits, run affected cases first. Include consumers of changed fixtures and helpers.
---

# Preserve behavior while moving a test

Record the active scenarios before moving code. Capture variant IDs, markers, trigger count,
outbound fields, completion signal, asserted effects and cleanup. Passing totals alone cannot
show that a negative case still sends the same request.

## Extract a reader safely

Imagine moving polling out of an HTTP client. Leave one direct lookup that returns the
original status and body. Introduce a reader for the documented transitional condition. Keep
the decision about the correct final value in the caller.

Compare these traces before and after extraction.

| Observations            | Required behavior                          |
| ----------------------- | ------------------------------------------ |
| Pending then confirmed  | Two reads for the same ID                  |
| Rejected then confirmed | Stop at rejection                          |
| Wrong ID pending        | Surface the wrong ID immediately           |
| Pending throughout      | Bounded timeout with the final observation |

Feed the reader a sequence of responses and count the reads. A second read after a terminal
rejection would let a later success hide the failure. For a deadline-based reader, also test
elapsed time and the final diagnostic with a controlled clock. Keep direct access to the raw
read for callers that must see the initial pending state.

## Check the migration boundary

Move a representative success and a rejection together. Keep report identity stable where the
reporting system uses it for history. Compare a deliberate failure, including its original
error and cleanup, then migrate other callers. If identifiers change, document the old-to-new
mapping.

An already weak check may deserve a fix. Identify the behavior change separately so a reviewer
can distinguish coverage added from coverage preserved.
