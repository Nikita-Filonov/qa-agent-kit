# Async HTTP API tests

Use the existing HTTPX AsyncClient builder and async domain methods. Await network calls,
async event hooks and fixture cleanup; model construction and pure assertions stay ordinary
synchronous functions. Do not introduce asyncio.run within an async pytest test.

Match pytest-asyncio mode and loop scopes to installed versions. A session-scoped client
must not depend on a shorter-lived loop. Prefer an async context manager or yield/finally
fixture for client ownership; call aclose when that is the established lifecycle.

Keep independent state for concurrent requests. asyncio.gather is useful only when the
scenario permits concurrent operations; it is not an automatic conversion of a sequential
business workflow. Preserve raw responses for error cases.
