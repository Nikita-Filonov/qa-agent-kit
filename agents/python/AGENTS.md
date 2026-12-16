## Python conventions

Use the project's supported Python version, dependency manager and test runner. Record their
actual versions and commands in the project context. Keep dependencies in the existing manifest.

Keep test scenarios readable. Put reusable interactions in clients or pages, preparation and
cleanup in fixtures, typed data in models and domain checks in assertion helpers. Introduce
only the layers the project needs.

Match the project's synchronous or asynchronous execution model. Own clients, connections,
browsers and background tasks through fixtures or context managers. Use explicit timeouts and
condition-based waiting. Keep mutable test data local to a case or worker.

For pytest projects, use fixtures with deliberate scopes and parametrize meaningful scenario
variations. Confirm test collection, run the affected tests and apply the project's formatter,
linter and type checker. Use reporting flags only when the relevant plugin is installed.

Choose HTTP, gRPC, WebSocket, UI, isolated or load-testing skills according to the task.
