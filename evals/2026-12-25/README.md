# Skill evaluation · 2026-12-25

We compared how agents tested the same contracts with and without QA Agent Kit.
**Both groups detected 96 of 97 primary defects.** Both missed a reset after a
rejected card update. Blind reviewers preferred the Kit solution in 14 of 18 pairs.
They judged code and reports separately from the defect checks.

| Series | Skills | Tasks | Initial solutions | Follow-ups | Control detected | Kit detected | Review wins (control / Kit / tie) |
| ------ | ------ | ----- | ----------------- | ---------- | ---------------- | ------------ | --------------------------------- |
| Pilot  | 4      | 3     | 6                 | 3          | 31/31            | 31/31        | 0 / 3 / 0                         |
| Second | 15     | 15    | 30                | 5          | 65/66            | 65/66        | 2 / 11 / 2                        |
| Total  | 19     | 18    | 36                | 8          | 96/97            | 96/97        | 2 / 14 / 2                        |

The **44 solutions** include eight fresh generations after instruction changes.
Neither those generations nor the 12 additional probes contribute to the initial scores.

## Comparison

Each agent started in a fresh context with a separate copy of a synthetic project
and the same task and contract as its counterpart. The Kit group also received
generated `AGENTS.md` instructions and either a language bundle (pilot) or one
targeted skill (second series). Isolation relied on directories and instructions.
Agents had no separate virtual machines.

For executable tasks, the original suite had to pass before we changed one behavior
at a time. We inspected failures to distinguish detections from setup errors.
Reviewers saw anonymized A/B pairs before follow-ups. They compared coverage,
readability, isolation, resource ownership and diagnostics. Style could reveal a group.

## Task results

Each score applies to **both** initial solutions. A dash marks a report or plan
assessed by review. Go setup and HTTP testing shared the limits task.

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

[Case results](cases.csv) list the 97 primary defects and 12 additional probes.
Compare each outcome with `expected`. A defect should produce `fail` and a compatible
change should produce `pass`. An `error` means setup failed. A blank means no repeat.
The revised column shows the last generation for that task.

## Additional probes

These changes tested assumptions beyond the primary set. A false alarm means a
suite rejected behavior allowed by the contract.

| Task      | Change                                      | Control     | Initial Kit | Last repeat         |
| --------- | ------------------------------------------- | ----------- | ----------- | ------------------- |
| passes    | Accept a negative redemption                | Caught      | Caught      | Missed              |
| board     | Replace the title span with strong          | Passed      | False alarm | Passed              |
| board     | Request an extra stylesheet                 | False alarm | Passed      | Setup error         |
| limits    | Reset a saved limit on rejection            | Caught      | Missed      | Caught              |
| limits    | Return Limit instead of limit               | Caught      | Missed      | Caught              |
| limits    | Reject positive limits outside the contract | Passed      | Passed      | Failed during setup |
| cards     | Report two errors for expiry                | Passed      | False alarm | Passed              |
| cards     | Use another internal validation code        | Passed      | Passed      | Passed              |
| cards     | Add an X-Reason header on conflict          | Passed      | Passed      | Passed              |
| websocket | Omit an optional tick                       | Passed      | Passed      | —                   |
| locust    | Issue an ID containing a dot                | Passed      | False alarm | Passed              |
| locust    | Issue a duplicate ID                        | Caught      | Caught      | Caught              |

The Go repeat asserted that setting 17 succeeded during preparation. This appears
as `fail` in the CSV. The UI fixture error appears as `error`. The cards probe named
`alternate-message` changed only the response header.

## Instruction changes and follow-ups

- **Pilot.** Guidance separated client setup from debit assertions, scoped UI locators
  to row content and added exact JSON key checks and non-default state to Go.
  The three repeats caught all 31 primary defects. They also exposed the negative
  amount, stylesheet and positive-limit assumptions above. Later edits called for
  separate zero and negative cases, counting only relevant API calls and using
  contract-supported setup values. Those edits received package checks only.
- **Design.** Eight headings hid extra independent data rows. After the skill counted
  each execution against the budget, the new plan fit eight runs. No booking service
  was available to execute the plan.
- **Cards.** The skill now asks for a saved, non-default value and a read after
  rejection. All three repeats caught 9/9. The first accepted all three compatible
  probes. The next required a specific internal error code. The final wording limits
  validation checks to contract terms. The last suite accepted all three probes.
- **Locust.** The skill now treats IDs as opaque path segments. The repeat caught
  3/3, accepted a dotted ID and rejected a duplicate. A local smoke run used two
  users for five seconds. Failed setup produced no reads.

## Local replays

Run each block from the repository root. These scripts run saved tests on temporary
copies and exit successfully only when the observed outcomes match the study.
They require no agent or paid API. A new generation with current skills is a separate
[comparison](../README.md#repeat-a-study).

### Replay the card update

Write API tests against the [ASGI service](cards/service.py) that verify the
[card contract](cards/CONTRACT.md), including persisted state after rejection.

```bash
cd evals/2026-12-25/cards
uv run --no-project --python 3.12 --with-requirements requirements.txt python replay.py
```

All 20 tests pass on the original. The [replay](cards/replay.py) resets expiry to 7
before returning 409. The [control](cards/control.py) and [initial Kit](cards/initial.py)
start at 7 and miss the write. Only the [last repeat](cards/revised.py) fails.
It saved 14 and reads back 7.

### Replay the reading queue

Test saving the second of two same-title articles, including a 503 and retry.
The [contract](board/CONTRACT.md) uses a [local page](board/index.html) and
Playwright routes. Install the matching Chromium shell once.

```bash
cd evals/2026-12-25/board
uv run --no-project --python 3.12 --with-requirements requirements.txt playwright install chromium --only-shell
uv run --no-project --python 3.12 --with-requirements requirements.txt python replay.py
```

The [replay](board/replay.py) runs two tests per suite. All pass on the original
and catch a wrong retry notice. Changing only the title tag from `span` to `strong`
breaks both [initial Kit tests](board/initial/tests/reading_queue.py).
The [control](board/control/tests/test_reading_queue.py) and
[repeat](board/revised/tests/reading_queue.py) accept the change.

### Replay the spending limits

Test the [HTTP contract](limits/CONTRACT.md) using Axiom v1.26.0 and a fresh
[loopback server](limits/api.go). Use Python 3.11+ and Go 1.26.

```bash
cd evals/2026-12-25/limits
python3 replay.py
```

All three pass on the original. The [replay](limits/replay.py) separately resets
the saved limit to 40 on a 422 and changes the response key from `limit` to `Limit`.
The [initial Kit suite](limits/initial/limits_test.go) misses both. It starts at 40
and its typed decoder accepts the renamed key. The [control](limits/control/limits_test.go)
and [repeat](limits/revised/limits_test.go) catch both. The control saves zero,
which the contract guarantees. The repeat relies on support for 17.

## Versions and limits

- **Pilot.** The local build commit is unknown. The installed skill texts match
  revision `dd4f7fc` with the archived `follow-up.diff` reversed for the repeat
  and both `follow-up.diff` and `pilot.diff` reversed for the initial solutions.
- **Second series.** Initial SKILL.md files match `dd4f7fc`. The final design,
  HTTP and load texts match `b7b2197`. The archive preserves both intermediate
  HTTP revisions as changes from the initial text.
- **Scope.** Exact models, launch settings and verbatim chat prompts were not
  recorded in the retained files. One initial pair per task cannot establish a
  general advantage or isolate the skill's effect from the project instructions.
  CI checks ran locally. Hosted runners, Windows and artifact uploads were outside
  the study.

The local archive contains contracts, projects, all 44 solutions, instruction changes,
checks, results and the blind review key. Its SHA-256 identifies the sanitized copy.

```text
78fd6cffc76544ba8534e3c75b4c386c5ef8ac44be982255ae43ff1d86554009  qa-agent-kit-evaluations-2026-12-25.zip
```
