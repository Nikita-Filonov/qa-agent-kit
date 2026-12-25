# Which direction should dependencies point?

Start at the test and follow calls down to the network. Follow construction separately. A
fixture can build a client, a reader and an expectation at once. The client still needs to
work when the other two are absent.

## Two paths through Orders

| Path         | Trace                                                                                                      |
| ------------ | ---------------------------------------------------------------------------------------------------------- |
| Construction | [Fixture][expectations] receives a reader and a warehouse client, then injects them into an expectation    |
| Execution    | [Expectation][warehouse] asks the reader for a decision and the client for stock                           |
| Protocol     | [Warehouse client][http-warehouse] supplies a route and IDs to the HTTP layer                              |
| Comparison   | Assertions take values and name differences. They can run against deliberately wrong data without a server |

Keep environment discovery, credentials and fixture resolution at construction boundaries.
Pass the target of a read explicitly. If a profile client looks up “the current user” whenever
it receives a missing ID, a negative case can silently test a valid account.

## Find a hidden dependency

Try to express a read as actor B for an object created by A. The target ID must survive the
change of credentials. A private client bound to one actor is reasonable. A client that also
replaces the supplied target with that actor’s ID prevents this check.

A handler may use the generated protobuf type for decoding and the test may use it for the
same wire contract. A production function that computes a discounted total is a poor source of
expected values. For the distinction, see [independent results][assertions].

## Trace a second service without introducing a cycle

Imagine extending Orders with payment authorization. Orders knows a public order ID. A payment
operation may assign a separate authorization ID. The test needs to keep both.

1. Define a purchase input in the scenario's domain. Give each service a mapping for fields it
   accepts. The payment mapping can take the order ID returned by a verified receipt.
2. Let the payment client depend on its own contract and transport. It has no reason to import
   the order reader, the warehouse fixtures or their settings.
3. Store the two IDs under distinct names where the operations meet. A single `id` overwritten
   after each call makes a lookup against the wrong resource easy to miss.
4. Give the cross-service check the original amount and currency, the observed IDs and the
   necessary readers. Keep the expected amount independent of the payment serializer.

A cyclic import between the order and payment clients points to coordination in the wrong
place. Move the call sequence to the caller. A shared account identifier alone does not
justify a shared response schema. See the
[Python package decision][package-organization] and the
[Go package decision][architecture-package-organization].

## Check the edit

Read imports in both directions. A new status constant should not make transport import a test
suite. A new business rule should not make a builder open a connection. Resolve a cycle by
passing the smallest input to the consumer. Moving both sides into a package called “common”
preserves the cycle in the design.

[expectations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/expectations.py
[warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/warehouse.py
[http-warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/http/warehouse.py
[assertions]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/principles/assertions.md
[package-organization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/package-organization.md
[architecture-package-organization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/package-organization.md
