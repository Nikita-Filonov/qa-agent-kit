---
name: python-write-api-tests
description: "Write or extend Python HTTP API tests in pytest, including HTTPX clients, Pydantic models, rejected requests and persisted state."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Test an HTTP operation in Python

Read the endpoint contract and trace a nearby pytest case through its fixtures, client
and assertions. Determine the project's sync or async mode, supported model version and
which user owns the data. Identify the status, response fields and state change at risk.

## Send the intended request

Use the [HTTP client boundary](standards/python/concepts/clients/http.md). Keep connection
settings, credentials, timeouts and hooks in the transport. The endpoint method builds
one request. Expose the raw response when the test needs headers, a denial or a malformed body.
For a concrete split, compare [the two client methods](examples/python/concepts/clients/http/orders.py).

- For partial updates, check [field presence](standards/python/concepts/schemas.md). Preserve
  omission, explicit null and zero through serialization. Use a narrow raw payload path
  when the invalid value would otherwise fail inside the test before reaching the service.
- For async projects, match the [fixture and loop lifetimes](standards/python/pytest/async-execution.md).
  Await network operations and teardown. Keep pure comparisons synchronous.

## Check what changed

Check status before decoding the relevant success or error model. Verify significant
fields against [independent inputs](standards/base/principles/assertions.md). Check raw types
and required fields before model coercion or defaults can hide a violation. For a 204,
verify the empty body directly and skip JSON decoding.

Follow the [duplicate registration](examples/python/projects/chat/tests/users/test_registration.py)
through its [domain assertions](examples/python/projects/chat/assertions/users.py). The
second request changes the name under the same ID. Reading the original profile afterward
catches an overwrite even when the rejection looks correct.

For each rejected update or omitted field that must preserve state, first save a
contract-supported value different from the initial one. Verify it with a read.
Repeat the read after the operation and compare against that saved value. Starting
at the default can hide a reset.

For a field validation error, find the entry for that field. Check the exact code,
message, number or order of errors only when the contract defines them.

For delayed writes, [bound the follow-up reads](standards/python/concepts/polling.md)
without resending the mutation. Check the [stopping conditions](examples/python/concepts/polling/test_projection.py)
for rejection, a wrong identity and an exhausted budget.

Run the focused cases and affected neighbors. Report the observed response, any
independently verified effect and how test-owned data was released.
