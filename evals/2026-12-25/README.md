# Skill evaluation · 2026-12-25

Both groups detected **31 of 31** primary defects in the pilot and **65 of 66** in the
second series. Both missed a rejected update that reset a saved value. A fresh agent
using revised instructions caught it.

Blind reviewers preferred the initial kit solution in 3 of 3 pilot tasks and 11 of 15
second-series tasks. The control won two comparisons and two were tied. Review choices
describe code and reports. The primary defect counts were equal.

## Replay the card update

Run from the repository root with uv. The replay uses an in-process ASGI app.

```bash
cd evals/2026-12-25/cards
uv run --no-project --python 3.12 --with-requirements requirements.txt python replay.py
```

The [contract](cards/CONTRACT.md) requires a negative expiry to return 409 without
writing. The [control](cards/control.py) and [initial kit](cards/initial.py) tests
start at 7. A reset to 7 goes unnoticed. The [revised suite](cards/revised.py)
first saves 14 and reads it back.

The [replay](cards/replay.py) runs all three suites against the [service](cards/service.py)
and a temporary copy that resets expiry before returning 409. All 20 tests must pass
on the original. Only the revised rejection test should fail on the copy, observing
7 instead of 14. The replay exits successfully when both predictions hold.
The service and tests retain the original logic with formatting changes.

## Task results

Each count is the number of primary defects detected by **each** original group.
A dash indicates a report or test plan assessed by review. Go setup and HTTP testing
shared one task. Reviewers saw anonymized pairs before the follow-ups.

| Task        | Skill                               | Detected | Preferred | Review evidence                                      |
| ----------- | ----------------------------------- | -------- | --------- | ---------------------------------------------------- |
| passes      | python-write-isolated-tests         | 11/11    | Kit       | Recorded debit attempts after timeout                |
| board       | python-write-ui-tests               | 10/10    | Kit       | Separate page, row identity and routes               |
| limits      | go-setup-axiom + go-write-api-tests | 10/10    | Kit       | Registered cases, fixture and typed client           |
| project     | qa-analyze-project                  | —        | Kit       | Traced both CI selections and test order             |
| coverage    | qa-analyze-coverage                 | —        | Kit       | Proposed nonzero neighboring stock                   |
| review      | qa-review-tests                     | —        | Kit       | Linked masked failures to specific fixes             |
| design      | qa-design-test-scenarios            | —        | Control   | Kept independent runs within the limit               |
| inbox       | qa-debug-tests                      | 2/2      | Kit       | Distinguished assertion and teardown failures        |
| polling     | qa-refactor-tests                   | 2/2      | Kit       | Included the last observation on timeout             |
| cards       | python-write-api-tests              | 8/9      | Kit       | Strict types and visible PATCH call                  |
| python-grpc | python-write-grpc-tests             | 8/8      | Tie       | Both checked stream order and termination            |
| websocket   | python-write-websocket-tests        | 8/8      | Kit       | Correlated replies and diagnosed stray ticks         |
| locust      | python-write-load-tests             | 3/3      | Kit       | Guarded the target and classified transport failures |
| python-ci   | python-configure-test-ci            | 7/7      | Kit       | Checked test IDs and the call phase                  |
| go-grpc     | go-write-grpc-tests                 | 8/8      | Kit       | Scoped client cleanup to each attempt                |
| dispatch    | go-write-isolated-tests             | 9/9      | Kit       | Explicit expected calls for each scenario            |
| parcels     | go-refactor-axiom-tests             | 4/4      | Tie       | Both preserved case IDs and cleanup                  |
| go-ci       | go-configure-test-ci                | 6/6      | Control   | Required a run and pass for each nested case         |

[Case results](cases.csv) contain 97 primary defects and 12 additional probes.
Compare each outcome to `expected`. A `fail` is the desired result for a defect.
A `pass` is expected for a compatible change. An `error` marks a setup problem.
Blank cells mean no repeat. The revised column shows the last generation for that
task. Additional probes are excluded from the primary counts.

## What changed and what remained

- **Pilot.** The repeat detected resets and incorrect JSON key casing in Go and accepted
  equivalent title markup in the UI. It missed negative redemption amounts, failed setup
  with an extra stylesheet and assumed support for setting a positive limit. The last
  instruction edits after this repeat received package checks only.
- **Second series.** The revised plan fit eight independent runs. Three fresh HTTP
  solutions detected the reset. The last also accepted multiple validation messages
  and a different error code. The revised Locust scenario accepted dotted IDs and
  rejected duplicate IDs. Its local smoke used two users over five seconds.
- **Scope.** CI tasks exercised local scripts and workflow syntax. The booking plan
  had no running service. A single initial pair per task cannot establish a general
  advantage or separate the effect of shared instructions from the skill itself.

## Provenance

The pilot used local builds with language bundles. The second series installed one
skill per task. Both included generated project instructions for the kit group.
Each agent used a separate directory and a fresh context. The exact model settings
and pilot commit were not recorded. The second-series initial skill texts match
`dd4f7fc`. The revised design, HTTP and Locust texts match `b7b2197`.

The retained archives are local. Their SHA-256 values identify the source data for
this report. Only the card replay is self-contained in this repository.

```text
0d8eea3a337161ab15a8fbd1203b56e3c9e94c1d3ff2a90b366ec4ce38b21f9e  qa-kit-practice.zip
4831fd358ffc2c91256d331e4768bb7afda27b281ddab0b475bb582b8eec9600  qa-kit-15.zip
```
