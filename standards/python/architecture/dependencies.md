---
rules:
  - Express fixture ordering through explicit pytest dependencies.
---

# Wire capabilities with pytest

A test can request an expectation without knowing how to construct a broker consumer. That
does not give every client permission to resolve its own fixtures. Use function parameters to
describe the graph.

[python/projects/orders/fixtures/expectations.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/expectations.py#L22-L26)

```python
@pytest.fixture
def reservation(
    reservation_reader: ReservationReader, warehouse_client: WarehouseHTTPClient
) -> ReservationExpectation:
    return ReservationExpectation(reservation_reader, warehouse_client)
```

Here two dependencies serve different reads. The reader understands the temporary missing
reservation. The HTTP client can inspect stock immediately. Turning every product read into a
poll would change negative tests that need the first response.

## Locate activation

Trace
[order creation][test-create-order]
backwards. The test requests an expectation, which needs an
[observer][workflows], which needs a
[consumer][kafka]. The consumer records
starting offsets before the trigger because setup is part of this dependency graph.
Constructing it inside `verify_with_event` would move activation after publication.

Use an explicit fixture dependency for required setup order. A mark can request a side effect
whose value the test does not use. The order of names in a test signature is a poor way to
express causality.

## Register without opening

The Orders [root plugin list][conftest] imports
fixture definitions during collection. Its
[settings][config] are constructed at import time.
Adding a required payment token there would break collection of an unrelated warehouse case on
a worker without that token.

For the proposed [Payments cases][project-structure], register the
fixture module once. Load the optional service's required credentials inside the payment
settings fixture and validate them before opening its client. Let an HTTP-only payment test
depend on that client alone. Only a case observing a decision needs the consumer and its
starting offsets.

Check collection without payment credentials, then select a warehouse case. Both should still
work. A payment case missing required credentials should fail during setup, before its first
business operation. A blanket skip can hide a broken CI configuration.

## Check the graph

Use `python -m pytest --fixtures-per-test` to list a test’s dependencies. Run the same
test with `--setup-show` to see when pytest creates and releases each fixture. Compare
that output with an HTTP-only test in the same package. If both open a Kafka consumer,
look for an autouse fixture or a shared dependency. See [fixture ownership][fixtures].

[test-create-order]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/orders/test_create_order.py
[workflows]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/workflows.py
[kafka]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/kafka.py
[conftest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/conftest.py
[config]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/config.py
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/project-structure.md#add-payments-to-orders
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/fixtures.md
