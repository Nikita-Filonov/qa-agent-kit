# Skill evaluations

[2026-12-25 · 18 tasks covering 19 skills](2026-12-25/README.md) ·
[Case results](2026-12-25/cases.csv) · [Replay a missed defect](2026-12-25/README.md#replay-the-card-update)

Each record compares agents given the same task with and without the kit. A replay runs
saved code. Measuring a change to a skill requires fresh agents.

## Record a comparison

1. Write a synthetic contract, task prompt, starting project and review criteria. Decide
   which defects must fail and which valid changes must pass before generating solutions.
2. Use separate clean copies and fresh sessions. Keep the model, tools, time budget and
   prompt fixed. Give the kit group the selected skills and generated project instructions.
   Keep the control free of both. Keep probes and other solutions out of view.
3. Run each solution on the original project first. Change one behavior at a time in a
   fresh copy. Inspect failures for the expected cause. Record setup errors separately.
   Compare anonymized solutions for clarity, coverage, isolation and diagnostics.
4. Add a dated folder with a short report and per-case outcomes. Record the source revision,
   model and settings when available, commands, review decisions, misses and limitations.
   Label later probes and repeat runs. Keep earlier results intact.
5. Include a small replay when it explains the result. Keep full logs, traces, environments
   and archives outside Git. Record checksums for retained archives. Review files for
   private data before sharing.

Run replays on demand. Routine CI validates documentation and packaging without starting
models, browsers or evaluation services.
