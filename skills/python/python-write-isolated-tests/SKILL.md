---
name: python-write-isolated-tests
description: "Write Python tests with controlled HTTP or gRPC dependencies, Playwright routes or event inputs. Use to isolate application behavior and verify outbound interactions."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Isolate a Python integration

Name the component whose decision must stay real, the input it receives and the dependency
you control. Trace the public entry point before choosing the seam. Keep the production
mapping and decision under test. Build the expected result independently.

## Choose the seam

- **Service calls.** Use [dependency doubles](standards/python/concepts/mocks.md) at the
  existing transport boundary. Verify schema, method and request identity. For gRPC,
  reproduce the contractual status and metadata. Make unexpected calls visible.
- **Browser.** Install [Playwright routes](standards/python/ui/browser-lifecycle.md) before
  navigation. Match the URL and method narrowly and confirm interception. Compare the
  [Tasks routes](examples/python/projects/tasks-ui/fixtures/mocks.py) with the resulting
  DOM. The check covers frontend behavior, leaving server persistence outside its scope.
- **Events.** For a consumer, publish the input and observe its effect. For a producer,
  prepare the observer before triggering a write. Follow the
  [Kafka positions](standards/python/concepts/clients/kafka.md) and
  [replay check](examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py).
  Wait for processing evidence before checking unchanged state. A commit alone cannot
  establish the business result.

## Separate setup from the operation

When several pytest cases share client wiring, let a fixture own the client lifetime
and inject a fresh recording double. Follow the [Checkout fixtures](examples/python/projects/checkout/fixtures/checkout.py).
Keep the public request in the client and the expected interaction in a domain assertion.
The scenario chooses the simulated reply and calls the operation explicitly.

## Test both sides of the boundary

In [Checkout](examples/python/projects/checkout/tests/checkout/test_quote.py), verify the
quoted amount and the exact price lookup. The contract requires a positive quantity. Check
zero and a negative value independently. Both must fail before any lookup.
Inspect the [request ledger](examples/python/projects/checkout/assertions/checkout.py)
to see how a duplicate or unexpected call becomes observable. Use a separate positive case
to verify the recording setup. Give each case a fresh call history.

Use test-owned data and per-case rules. Restore overrides and close observers on failure.
Run the selected case and its control. Report what stayed real, what was simulated
and where the evidence ends.
