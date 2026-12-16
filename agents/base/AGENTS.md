# Project instructions

## Project context

Record the actual test directories, supported environments, dependency installation and
verification commands here. Keep these details current as the project evolves.

## Working rules

Read the affected code and neighboring tests before editing. Follow the existing architecture
and the user's requested scope. Use requirements and accepted contracts for expected behavior;
report contradictions instead of adjusting assertions to match a defect.

Keep scenarios, clients, data preparation and assertions in their established layers. Use
explicit names, typed boundaries and straightforward control flow. Extract shared behavior
when it has a clear responsibility.

Own test data and resources explicitly. Cleanup must run after failure. Isolate shared mutable
state before running tests in parallel. Keep credentials out of code, logs and reports.

## Verification

Run the smallest meaningful check, then the affected suite. Preserve assertion strength and
failing exit codes. Report commands, results and unavailable prerequisites accurately.
Investigate flaky behavior; a successful rerun does not explain the original failure.

Use the installed skills for task-specific workflows and protocol details.
