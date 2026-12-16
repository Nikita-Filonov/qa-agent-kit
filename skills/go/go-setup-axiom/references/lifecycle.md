# Axiom lifecycle decisions

Checked against Axiom v1.24.0. Inspect the installed version before applying exact APIs.

- A runner resource is lazy and cached for its owning runner lifecycle. A fixture is lazy
  and cached for one attempt. Registering either does not execute its constructor.
- Typed `DefineResource` and `DefineFixture` definitions combine a name and constructor;
  `.Get(...)` resolves them. A runner-level fixture is still attempt-scoped.
- Fixture dependencies clean up in reverse construction order after `AfterTest`; resource
  dependencies clean up after `AfterAll`. A borrowed connection has no second close owner.
- If construction fails, release partial acquisitions inside the constructor: its returned
  cleanup is not registered on setup error. Preserve a meaningful failure result.
- `UseFixtures` can activate required preparation explicitly. Place reset before setup and
  setup before the tested action. `cfg.Setup`/`cfg.Teardown` execute immediately; they label
  operations, not deferred hooks. Return cleanup from the owning fixture/resource.
- A parameterized fixture selects a cached value for an attempt. Resolving it again does
  not create another object. Expose a factory when a case needs several fresh objects and
  account for each object's cleanup.
- Toolset `Bind` must precede `Action`/`Use`. An eager builder resolves dependencies during
  binding; a lazy accessor resolves on use. Keep required time-sensitive setup explicit.
- Register suite methods with the suite runner. A shared suite instance is sequential;
  use the supported suite factory for independent parallel instances. Runtime maps, slices
  and external entities still need their own isolation; safe construction is not safe sharing.
- `cfg.T()` returns the active native test; `cfg.TB()` preserves installed test-handle
  decorators. Use the assertion adapter expected by the selected reporter. An emitted `cfg.Assert`
  event does not compare values or fail a test. Fatal assertions must remain on the owning
  test goroutine; workers return results/errors to it.
- Retries get fresh attempt fixtures but keep runner resources. A failed earlier attempt
  remains a failing native Go test even if a later diagnostic attempt succeeds.

Primary references: [fixtures](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/fixture),
[resources](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/resource),
[suites](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/suite),
[toolsets](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/toolset),
[assertions](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/assert),
[retries](https://github.com/Nikita-Filonov/axiom/tree/v1.24.0/docs/retry).
