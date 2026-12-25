---
rules:
  - Preserve the test exit status. Report failures, cleanup errors and checks you could not run.
  - Keep credentials out of code, logs and report attachments.
---

# Why do the runner and the report disagree?

Suppose one case fails once, succeeds on a retry and appears green in a report. Before
investigating the assertion, decide what each counter measures.

## Keep the identities separate

| Unit              | Example                                         | Use it to answer                                     |
| ----------------- | ----------------------------------------------- | ---------------------------------------------------- |
| Selected scenario | Rename a user, accepted variant                 | Was the required behavior included?                  |
| Execution         | One invocation of the registered case           | Was it invoked more than once?                       |
| Attempt           | First execution attempt, then a retry           | How many attempts started, including setup failures? |
| Operation         | One PATCH, one independent read                 | How many requests reached the boundary?              |
| Result            | One adapter output for a selected attempt       | What evidence survived reporting?                    |
| Job               | Process and artifact collection across packages | Did the required verification complete?              |

One attempt can fail in setup and issue zero writes. Another can issue several requests to
observe one change. Counting report steps cannot establish the number of network calls.

## Follow a retry through Go and Allure

Consider an Axiom v1.26.0 case with two allowed attempts and the testallure adapter enabled.
The first attempt fails a comparison and the second passes. The runner retains one run ID
and two attempt numbers. Expect two raw results. Go retains the failed subtest and returns
a failing verdict even if a viewer groups retries.

A filter exclusion has no selected attempt to report. A selected skip can produce a skipped
result. A case absent from suite registration is missing before either decision. Compare the
expected names with the actual run before interpreting a lower result count.

## Collect parallel results once

Give each run, matrix job and worker a distinct destination where necessary. Record the
expected producers. Preserve the original result files and the command status before
generating a summary.

- If two workers both write `failure.png`, use the owning test's output directory before
  collecting the files.
- If a worker archive is missing, mark the set incomplete. The successful cases that arrived
  cannot explain the missing shard.
- If a pipeline reruns one shard, keep its prior attempt distinguishable. Copying the same
  file into two input directories can also make one attempt appear twice.
- If a process fails during build or teardown, preserve the diagnostic even when all available
  case results are green.

For pytest, compare collected node IDs, the executed
selection, phase failures and the job result. Different adapters can group setup and teardown
differently. Check the raw artifact for the version in use.

## Probe one failure at a time

Use a fresh output directory for each run. First exclude a known sibling and check that it
leaves no stale result. Then fail a domain check and inspect the value, identity and owning
step. Finally fail cleanup after a successful action. Verify the original command exits
unsuccessfully and that a reader can locate the teardown failure. Keep report generation and
the job verdict separate.
