# Choose a package by the capability it owns

A warehouse scenario can consume the same SKU through HTTP and Kafka. Start at the point where
it changes representation. The request schema, event decoder and reservation check belong to
different owners even when each mentions quantity.

| Code                                  | Candidate location          | Boundary                               |
| ------------------------------------- | --------------------------- | -------------------------------------- |
| Shared HTTP execution                 | `clients/http/base.py`      | No warehouse routes                    |
| Product lookup                        | `clients/http/warehouse.py` | One endpoint                           |
| Stock decision wire types             | `schema/events.py`          | No polling or fixture lookup           |
| Controlled input and expected balance | `testdata/products.py`      | No connection setup                    |
| Observation across records            | `workflows/events.py`       | Correlation and time budget            |
| Meaning of the first decision         | `expectations/events.py`    | Contract, identity and business fields |

[Orders][orders-guide] uses a separate schema package
because data crosses multiple boundaries.
[Chat][schema] keeps
operation-specific models beside their client. Both work when callers can find the owner and
importing it has no external side effects.

## Share the purchase input

In the [Payments extension][project-structure], the same purchase
crosses three service boundaries. Keep the
[order input][orders] for SKU and
quantity. Compose it with a known amount in minor units and a currency in
`testdata/purchases.py`. Only purchase cases need those fields.

| Proposed file               | Owns                                       | Reuses                                        |
| --------------------------- | ------------------------------------------ | --------------------------------------------- |
| `clients/http/payments.py`  | Authorization route and lookup by ID       | [HTTP execution][base]                        |
| `clients/kafka/payments.py` | Decision topic, key and serialized payload | [Kafka producer][producer]                    |
| `schema/payments.py`        | Payment receipt and decision types         | Shared primitives with identical constraints  |
| `expectations/payments.py`  | Match amount, currency and order reference | Verified order ID and original purchase input |

[OrderSchema][schema-orders] describes a whole
order returned by Orders. Use it for that contract. A payment receipt that carries only
`order_id` should validate that field directly. Otherwise a change to the order timestamps can
break decoding of an unrelated receipt.

A second client file is enough for the first two operations. Split a payments package out when
several related endpoints need a private mapper or share a family of models. Keep the same
public imports for existing callers where practical.

## Test a proposed package

Could a decoder run against bytes in a focused test without constructing an application or
reading credentials? Could a raw client issue a deliberately invalid request without invoking
an expectation? A negative answer usually indicates a dependency pointing back toward scenario
setup.

Keep `tools` for an identifiable technical capability such as
[deadline handling][polling]. Move
business-specific predicates to the consuming workflow. See
[dependency direction][dependencies].

[orders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/README.md
[schema]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/clients/http/users/schema.py
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/project-structure.md#add-payments-to-orders
[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/orders.py
[base]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/http/base.py
[producer]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/kafka/producer.py
[schema-orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/schema/orders.py
[polling]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/polling.py
[dependencies]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/dependencies.md
