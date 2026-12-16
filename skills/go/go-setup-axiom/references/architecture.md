# Ownership in an Axiom project

Keep tests readable as setup, action and verification. Start with the project's existing
boundaries; these roles do not require a separate package in a small example.

| Role | Owns |
| --- | --- |
| Scenario data | Intent, deterministic defaults and explicit case variants |
| Builder | Pure conversion from supplied values to the relevant wire contract |
| Transport | Connections, generic protocol execution, timeouts and safe diagnostics |
| Client | One typed operation on an API or storage contract |
| Workflow | Reusable preparation, multi-call actions or bounded observation |
| Expectation | Business meaning of a response and required side effects |
| Assertion | Actual value/protocol comparison and failure behavior |
| Resource | Safe shared dependency tied to one runner execution lifecycle |
| Fixture | Attempt-scoped composition, prepared state and cleanup |
| Toolset | Typed access to the suite's registered capabilities |
| Suite/case | Explicit selection of scenario, action and expected outcome |

Keep dependency direction toward simpler capabilities. A client must not resolve fixtures
or invoke expectations; a builder must not send requests. Pass clients and observations
to workflows/expectations instead of hiding lifecycle lookup inside them. A single read
does not need a workflow merely to forward the call.

Compose runners at actual ownership boundaries. The base runner owns common configuration
and reporting. Protocol/service runners add shared clients, metadata and fixtures. Cases
own their selected data and parameters. Avoid duplicating shared labels on every case.

Reuse a project's existing transport library when available, but keep public examples
self-contained with public modules. Never assume a private helper is an Axiom core API.
Use generic synthetic entities such as notes in examples; do not preserve an internal
service's domain, identifiers, topology or payloads under renamed fields.

The public [usage example](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/usage)
illustrates composition. Confirm exact APIs against the project's selected version.
