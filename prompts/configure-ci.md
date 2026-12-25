# Configure test CI

Use `python-configure-test-ci`.

Update [CI job] for [pytest selection]. Use the project's dependencies and readiness checks.
Verify required node IDs and handle empty or fully skipped runs. Preserve the test exit
status and keep sanitized artifacts on failure. Validate locally. Separate observed pipeline
results from checks still requiring CI.
