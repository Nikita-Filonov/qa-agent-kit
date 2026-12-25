# Skill evaluations

We give agents realistic QA tasks to see what their tests catch, where they break
on valid behavior and how clearly their reports explain the risks.

| Study                              | Skills | Tasks | Solutions | Evidence                                                                                   |
| ---------------------------------- | ------ | ----- | --------- | ------------------------------------------------------------------------------------------ |
| [2026-12-25](2026-12-25/README.md) | 19     | 18    | 44        | [Case results](2026-12-25/cases.csv) · [Local replays](2026-12-25/README.md#local-replays) |

## Compare two solutions

1. Start with a synthetic project and a written contract. Specify the task, constraints,
   review criteria, defects to catch and compatible changes to accept.
2. Give fresh agents separate copies and the same task. Keep the model, tools and budget
   fixed. Give only the Kit agent the selected skills and generated project instructions.
   Keep other solutions, hidden checks and review notes out of both sessions.
3. Run each suite on the original project. Introduce one change per clean copy.
   Count a detection only when a relevant check fails for the intended reason.
   Record setup errors, missed defects and false alarms separately.
4. Remove group labels, instructions and generated artifacts. Give reviewers the
   contract and A/B pairs. Ask for a preference or tie with evidence about coverage,
   readability, isolation and diagnostics. Reveal the key after the review.

## Repeat a study

A replay runs saved code. To evaluate a substantial skill change, give fresh agents
the same starting project and task, then repeat the checks and blind review.
Keep new probes and follow-up solutions separate from the initial comparison.

Save the report and case results under the study date. Record instruction revisions,
model settings when known, commands, review reasons, misses and limitations. Preserve
earlier findings. Keep small replays in Git and a sanitized archive of the full study
outside it. Record the archive checksum in the report.

Run replays on demand. Routine CI checks documentation and packaging without starting
agents, browsers or evaluation services.
