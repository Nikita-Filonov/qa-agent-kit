---
name: python-configure-test-ci
description: "Configure Python test jobs in CI, including pytest selection, service readiness, parallel execution, Allure results and failure artifacts."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Configure a Python test job

Read the current pipeline, dependency pins, working directory, test command and artifact
policy. Preserve the provider and package manager. Identify which checks can run locally
and which need a browser, generated contracts or live services.

## Reproduce the selection

Use the project's interpreter and install its declared plugins. Compare collected node
IDs under the [actual pytest configuration](standards/python/pytest/configuration.md)
with the intended cases. In [Orders](examples/python/projects/orders/pytest.ini),
`consuming` includes replays. Selecting a single source file can quietly narrow that set.

Follow the [job lifecycle](standards/python/integrations/ci.md). Start services with bounded
readiness checks. Give concurrent jobs independent ports, data and output paths. Capture
logs before teardown. Remove only resources owned by the job.

## Preserve the verdict

Save the pytest exit status across log piping, cleanup and report generation. Check an
empty selection separately from a failed test. Flag missing required results, including
runs where every case was skipped. Start with a fresh results directory.
For Allure, inspect the [reporting boundary](standards/python/integrations/allure.md)
and [attempt counts](standards/base/quality/reporting.md). Keep matrix artifacts distinct
and aggregate once. Generate HTML with the installed CLI version.

Check a [failed request summary](examples/python/concepts/reporting/test_response.py)
for leaked headers and query values before retaining artifacts. Keep publishing
credentials out of untrusted jobs.
Publish only to an authorized destination when requested.

Verify syntax and run the equivalent selection locally where possible. Check how a failed
case affects the job and retained artifacts. Report changes, required configuration keys,
artifact locations and observed CI results. Mark pipeline execution unverified without a run.
