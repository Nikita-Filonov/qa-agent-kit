---
rules:
  - Keep scenario intent in tests, protocol details in clients and business checks in assertions.
---

# Who owns each decision in a test?

A reviewer should be able to locate the cause of a wrong result before running the suite.
Follow one order for three units. The warehouse has ten. The request, the decision and the
remaining seven units come from different places.

## Assign the decision

| Question                                              | Owner                           | Change that belongs here                            |
| ----------------------------------------------------- | ------------------------------- | --------------------------------------------------- |
| Which variant are we exercising?                      | Scenario and test data          | Start with the last unit instead                    |
| How does the input cross this boundary?               | Builder and wire model          | Encode quantity under a new field                   |
| Where do credentials, deadlines and connections live? | Transport and its owner         | Change connection policy                            |
| What does one operation send and return?              | Domain client                   | Add a reservation lookup                            |
| What has to exist before the action?                  | Fixture or explicit preparation | Create a product and own its cleanup                |
| Which observations may be repeated?                   | Reader or workflow              | Wait for a decision on this order                   |
| Which observations together prove the result?         | Expectation                     | Relate the reservation to remaining stock           |
| Which value should match and how does it differ?      | Assertion                       | Compare the SKU with the input and name both values |

## Follow one call

[python/projects/orders/tests/warehouse/test_reservation.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation.py#L27-L32)

```python
        order = OrderCreatedData(sku=sku, quantity=stock_case.quantity)
        event = build_order_created(order)

        orders_producer.publish_order_created(event)

        reservation.verify(event.order_id, order, stock_case)
```

The [stock case][products] drives setup
and supplies the expected balance. The Kafka client publishes once. The
[expectation][warehouse] combines a
waiting reader and an immediate product read. A failed stock check should never publish
another order.

For a synchronous quote, one call and
[two direct checks][test-quote]
suffice. A package per row would make this harder to follow.

## Decide whether a check needs I/O

A warehouse refusal is a decision. In Orders the
[reservation reader][reservations]
repeats only a 404 with `{"detail": "No decision for this order"}`. A different 404 reaches
the caller immediately. Both `RESERVED` and `REJECTED` arrive in a 200 response. The
[domain check][warehouse] compares
the status and reason with the case. Waiting for `RESERVED` would turn every legitimate
rejection into a timeout.

| Layer                   | Input it needs                                 | Decision it can make                                                       |
| ----------------------- | ---------------------------------------------- | -------------------------------------------------------------------------- |
| HTTP transport          | Request, credentials and timeout               | An exchange completed or failed                                            |
| Warehouse endpoint      | Order ID                                       | How to request its reservation                                             |
| Reservation reader      | Response and remaining budget                  | Whether this exact response permits another read                           |
| Reservation check       | Response, original order and expected decision | Whether the returned reservation belongs to the order and matches the case |
| Reservation expectation | Reader, stock client and expected case         | Whether the decision and stock agree                                       |

Passing an expected remaining quantity into the reader would let it hide a double debit by
waiting for a later compensating change. Moving retries into the client would change every
caller, including a negative test that needs to see the first 404. Keep the wait with the
reader when it requires knowledge of the transition.

The same split works across protocols. In
[Users][rename-test], the writer returns an
HTTP result. A gRPC reader knows how to retrieve the authenticated profile. A check receives
the original or intended profile from the case. A reader that derives the expected name from
the last write response can bless a server that stored and echoed the wrong value.

## Who should perform setup?

Consider the same operation in three scenarios.

- A course must exist before the test exercises retrieval. The
  [fixture][courses] can require
  successful creation and own deletion.
- Creation itself is being tested. Keep the operation and its raw outcome in the case. Arrange
  release once the service supplies a usable identity.
- Invalid input must be rejected. A success-only fixture removes the refusal from the test's
  reach. Build only the invalid request and call the endpoint directly.

Change the role of the operation when the question changes. A method that prepares a valid
entity can coexist with a lower-level call that returns the unmodified response. See
[HTTP clients][http] and
[Go clients][clients].

## Review by changing one fact

Imagine the order is right and the stock is wrong. Find the exact comparison that fails. Now
change only the topic name. That edit should reach the transport through the domain client
without editing stock arithmetic. If both changes land in a generic helper, separate the
decisions along [dependency boundaries][dependencies].

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/warehouse.py
[test-quote]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/tests/checkout/test_quote.py
[reservations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/reservations.py
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[courses]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/fixtures/courses.py
[http]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/clients/http.md
[clients]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/clients.md
[dependencies]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/architecture/dependencies.md
