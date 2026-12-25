---
rules:
  - After Python changes, run the project's configured formatting, lint and type checks.
---

# What should fail the Python job?

Run each project from its own root with its supported interpreter, test dependencies and
service prerequisites. An isolated dependency set is especially important for
[Courses][courses-guide], where server and client use
different import roots.

## Keep the stages observable

1. Resolve pinned dependencies and required generated contracts. For
   [Tasks][tasks-ui-guide] obtain the exact frontend
   revision and browser.
2. Collect the selected nodes. Verify required IDs and markers before allocating a large
   environment.
3. Start the services for this job and check that the clients point to them. A broker can
   accept connections before the warehouse consumer starts.
4. Run the selected tests. Keep pytest’s exit code when piping logs or generating reports.
   Check for an empty selection and for runs where every required test skipped.
5. Retain results and diagnostics even after failure. Use a unique artifact directory per run,
   matrix job and attempt. Stop only resources this run owns.

For [Orders][orders-guide], a unique Compose name
separates project resources. Concurrent jobs sharing a host still need distinct host ports or
separate runners. Never remove volumes selected by another run.

## Challenge the job

Check a failed assertion and an empty selection separately. For the first, retain a failed
result and a failing job. For the second, verify that CI flags the missing tests and cannot
publish a previous run’s results. Start each job with a clean
[results directory][reporting]. Keep
publishing authorization separate from verification.

[courses-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/README.md
[tasks-ui-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/README.md
[orders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/README.md
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/reporting.md#collect-parallel-results-once
