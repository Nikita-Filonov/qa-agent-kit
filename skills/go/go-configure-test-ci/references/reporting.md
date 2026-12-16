# Reporting and plugin compatibility

Core Axiom and plugins are separate Go modules. Read each selected plugin's `go.mod` and
README before choosing a version or constructor; do not reuse the version number of core
for every plugin. Older examples may use an older Allure adapter and lifecycle.

Install reporting at the shared runner boundary, with its documented initialization and
flush/close behavior. Keep business steps in workflows/expectations and generic protocol
diagnostics in transports. Do not attach complete headers, cookies or payloads by default.

Allure results, generated HTML and publication are separate outputs. JUnit serves CI test
reporting; neither reporter changes the test process's exit code. Choose output paths that
do not collide across packages, workers or matrix jobs, and retain raw evidence on failure.

For shell pipelines, preserve the Go command's status, for example using a shell with
`pipefail` when teeing output. Run a known failing case to verify both exit status and
report contents. Axiom assertion events are observations, so assertion helpers must also
fail the current native test when the comparison fails.

Public references: [Allure plugin](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/plugins/testallure),
[JUnit plugin](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/plugins/testjunit),
[plugin model](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/plugins).
