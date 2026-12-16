# Async Playwright

Preserve playwright.async_api throughout the call chain. Locator construction remains
synchronous; browser actions and async expectations must be awaited. Do not wrap tests in
asyncio.run inside pytest's running loop.

Read the installed pytest-asyncio/Playwright plugin configuration before choosing fixture
decorators or loop_scope. In strict mode use the supported async fixture decorator; in auto
mode follow the project's conventions. Fixture scope and loop lifetime must be compatible.

Use async yield fixtures with cleanup in finally. Await context closure before collecting
finalized video artifacts, and stop tracing before closing its context. Avoid sharing a
Page or context across independent parallel scenarios. Confirm that pending tasks and
transport resources are closed after an assertion fails.
