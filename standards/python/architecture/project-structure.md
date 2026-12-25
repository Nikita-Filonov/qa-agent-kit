# Choose a Python test root

Follow the command the team actually runs. Identify the interpreter, dependency file, test
root, configuration, fixture registration and application entry point. A repository containing
several examples can have several roots.

## Choose a starting shape

| Need                                      | Study                        | What to keep local                             |
| ----------------------------------------- | ---------------------------- | ---------------------------------------------- |
| One service with a replaceable dependency | [Checkout][checkout-guide]   | ASGI composition and pricing rules             |
| Async protocol conversation               | [Chat][chat-guide]           | Event schemas, loop ownership and participants |
| Cross-service order journey               | [Orders][orders-guide]       | Domains, typed messages and observers          |
| Browser behavior                          | [Tasks][tasks-ui-guide]      | Page composition, frontend and request routes  |
| Traffic model                             | [Chat Load][chat-load-guide] | Locust entry point and virtual user lifetime   |

Start with one collected test that exercises the intended boundary. Add capability packages
when a concrete caller needs them. For an existing suite extend its established root and
dependency management. Keep test files under the domain that changes when a requirement
changes. Select protocol and level through [markers][markers].

## Add Payments to Orders

Assume a future version of the store authorizes a payment for each accepted order. The current
[Orders project][orders-guide] stops at inventory. Start
with the question each new test will answer.

| Question                          | Proposed owner                              | Trigger and observation             |
| --------------------------------- | ------------------------------------------- | ----------------------------------- |
| Unsupported currency?             | `tests/payments/test_authorization.py`      | Call Payments and check the refusal |
| How does Orders handle a decline? | `tests/orders/test_payment_decision.py`     | Inject a decline and read the order |
| Do all three decisions agree?     | [Order fulfillment][test-order-fulfillment] | Read order, authorization and stock |

For the last row let the real payment service make the decision. Injecting a successful event
here would bypass the integration this case promises to cover. Use the existing `e2e` marker
and register `payments` in [pytest.ini][pytest]
for service selection.

Keep these cases under one pytest root while they run against one store and use compatible
dependencies. An independently deployed Payments service alone adds no installation step. A
separately generated SDK with incompatible dependencies or a different execution environment
can justify a separate root. Keep the cross-service test in the suite that can start the full
journey.

## Verify a fresh checkout

Run the documented setup from the project directory and inspect collection. The examples reuse
top-level names such as `clients` and `fixtures`. A single process started at their common
parent can import a neighboring project’s modules. Run each root separately. In a shared
package use explicit package names and a deliberate import strategy.

For generated contracts, document the inputs, generation or checkout step and import root.
[Courses][courses-guide] separates its server
environment from the client and makes the protobuf path explicit.

[checkout-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/README.md
[chat-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/README.md
[orders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/README.md
[tasks-ui-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/README.md
[chat-load-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/README.md
[markers]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/pytest/markers.md
[test-order-fulfillment]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/orders/test_order_fulfillment.py
[pytest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/pytest.ini
[courses-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/README.md
