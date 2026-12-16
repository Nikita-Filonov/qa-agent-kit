---
name: python-configure-test-ci
description: "Configure Python test execution and Allure artifacts in CI using existing project commands and service lifecycle. Use for test pipelines, reporting and reproducible runner setup."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Configure Python test CI

Read the current pipeline, dependency constraints, test command, service configuration and
artifact locations. Preserve the team's CI provider and dependency manager. For Allure
integration details, read [reporting](references/allure.md).

## Make execution reproducible

Install declared dependencies with the supported Python version. Start required services
in an isolated environment and wait for actual readiness with a timeout. Keep credentials
in the CI secret store. Do not copy workstation .env contents into the pipeline.

Run the intended marker/test selection and preserve its exit code. Collect logs and Allure
results after failures without converting failed tests into a successful job. Publish
reports only through the project's authorized destination and permission model.

Use unique artifact names for matrix jobs and parallel workers. Decide explicitly which
state and history can be shared. Split test execution from privileged publication when
untrusted pull requests are involved. Avoid unnecessary write permissions on test jobs.

## Validate

Check syntax and run equivalent local commands where possible. Verify how a failing test
is surfaced and whether its artifacts survive. Check report generation separately from
report publication. Use current official action/tool documentation when selecting versions;
do not copy old workflow versions from a tutorial without checking them.

Return changed jobs, required secrets by name, commands, artifact locations and validation
results. If CI was not actually run, label the configuration as locally validated only.
