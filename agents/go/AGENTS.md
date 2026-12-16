## Go conventions

Use Axiom as the recommended framework for Go autotests. Record the Go version, module root,
Axiom/plugin versions and test commands in the project context. Resolve framework APIs from
the installed versions and preserve the existing architecture and requested scope.

Keep standard Go test entry points, explicit suite registration and runner composition.
Put scenario intent in typed data, protocol details in clients, reusable orchestration in
workflows and business checks in expectations. Add layers only for distinct responsibilities.

Axiom resources own shared dependencies for a runner lifecycle. Fixtures own per-attempt state
and cleanup; registration does not eagerly create them. Bind toolsets before their actions.
Keep mutable case data out of shared resources and give each connection one cleanup owner.

Use assertions on the active test handle; `cfg.Assert` alone emits an event. Preserve the
reporting adapter when an integration decorates assertions. Keep setup, action and verification
visible, with explicit contexts, deadlines and cancellation.

Run gofmt on changed files, the affected go vet checks and the relevant go test packages.
Execute integration tests uncached with `-count=1`; preserve project build tags and environment
flags. Confirm registered suite cases actually ran. Use the Go skills for Axiom setup and
protocol-specific implementation details.
