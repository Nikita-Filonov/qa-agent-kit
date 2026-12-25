---
rules:
  - Choose fixture scope by resource lifetime and isolation needs.
  - Protect setup that can fail before `yield` with `try/finally` or a context manager.
---

# Who acquires the value and who releases it?

Request a fixture when a test needs a dependency with a lifetime or a meaningful prerequisite.
Use a local value for a request whose fields distinguish the scenario. The same request object
should rarely be shared across unrelated tests.

## Choose by identity

| Requirement                          | Choice                               | Watch for                                        |
| ------------------------------------ | ------------------------------------ | ------------------------------------------------ |
| Same actor in two clients            | One actor fixture requested by both  | Repeated setup creating two users                |
| Several fresh records in a test      | Function-scoped factory              | Every successful acquisition needs cleanup       |
| Expensive reusable transport         | Wider-scoped channel or pool         | Credentials, loop affinity and mutable cookies   |
| Product must exist before the action | Explicit dependency or `usefixtures` | Signature order masquerading as dependency order |
| Different initial balances           | Named case feeding preparation       | Losing a zero value to a truthiness check        |

## Follow a dependency that must start early

Follow publication in the
[stock decision case][test-stock-decision].
It happens before `stock_decision.verify`. Opening the consumer inside that call could miss a
fast publication. Trace the dependency chain before moving code.

1. pytest resolves `stock_decision` from the
   [expectation fixtures][expectations].
2. Its `stock_events` argument requests a
   [workflow][workflows] backed by
   `warehouse_consumer`.
3. The [Kafka fixture][kafka] opens both
   decision topics. Entering the context takes a snapshot of the partitions and assigns the
   starting offsets.
4. The test can now publish. Verification consumes from the assigned positions. Teardown
   leaves the context and closes the consumer even on assertion failure.

[python/projects/orders/fixtures/kafka.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/kafka.py#L36-L39)

```python
@pytest.fixture
def warehouse_consumer() -> Iterator[KafkaConsumerClient]:
    with open_consumer(Topic.STOCK_RESERVED, Topic.STOCK_REJECTED) as consumer:
        yield KafkaConsumerClient(consumer)
```

The producer can serve several scenarios in a process. A consumer has a moving position.
Sharing that consumer across cases would make one case responsible for records another case
already polled. Changing its scope changes the test's meaning.

If publication moves into a setup fixture, give that fixture an explicit dependency on the
active observer. Requesting both fixtures in the test signature only ensures both are ready by
the time the test body starts.

## Control inputs without hiding them

In [product setup][products],
`prepare_stock` and the test both request `sku`. pytest supplies the same value during that
case. Generating another SKU inside setup would seed a product the order never references.

The default `stock_case` fixture supplies four variants. The
[replay test][test-reservation-idempotency]
overrides it by directly parametrizing `stock_case` with one accepted order. Its
`prepare_stock` prerequisite sees that same parameter. The two replay identities come from
`replay_event_id`. This yields two tests. Removing the direct override would also try to
replay rejected orders with a body designed for accepted orders.

Use `usefixtures` for a prerequisite whose return value the test does not consume. Passing
`@pytest.mark.usefixtures` to a fixture function is no substitute for an argument dependency.
Reserve automatic setup for a requirement shared by every test in its visibility scope.

Run
`python -m pytest --setup-plan -q tests/warehouse/test_reservation_idempotency.py tests/warehouse/test_stock_decision.py`
from Orders to inspect the planned sequence without a broker. A plan establishes dependency
resolution. Only a run against a real broker can establish that the observer opened in time.

## A failure before yield

[python/projects/courses/fixtures/courses.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/fixtures/courses.py#L20-L30)

```python
@pytest.fixture
def course(courses_client: CoursesGRPCClient) -> Iterator[Course]:
    request = build_course_request()
    response = courses_client.create_course_api(request)
    assert response.HasField("course"), "CreateCourse returned no course"
    course_id = UUID(response.course.id)
    try:
        assert_created_course(response.course, request)
        yield response.course
    finally:
        courses_client.delete_course(course_id)
```

The channel outlives the course. After obtaining a usable ID the fixture enters a protected
region **before** comparing the creation response. Moving that comparison above `try` leaks a
course on a mismatched field. If creation returns no usable identity, ordinary deletion by ID
is already impossible. Use an environment with a reconciliation strategy for that failure.

A yield fixture that fails before yielding does not reach ordinary statements after the yield.
An entered context manager or a `finally` already protecting the acquisition can still release
it. For several acquisitions use separate fixtures or an
[ExitStack factory][test-uploads]. Register each
release as soon as its handle is known. Avoid a finalizer that assumes later setup succeeded.

## Several acquisitions in one case

A [fixture that yields a creator][factories] lets a case
choose the number of acquisitions. Every acquisition still needs a release path.

[python/concepts/fixtures/test_uploads.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/fixtures/test_uploads.py#L16-L26)

```python
@pytest.fixture
def create_upload(upload_store: Path) -> Iterator[CreateUpload]:
    with ExitStack() as cleanup:

        def create(content: bytes) -> Path:
            target = upload_store / uuid4().hex
            cleanup.callback(target.unlink, missing_ok=True)
            target.write_bytes(content)
            return target

        yield create
```

The [upload factory][test-uploads] registers
removal before writing because it owns the unique local path and missing files are acceptable.
A remote create operation often returns the only usable ID. Register deletion after acquiring
that ID. A request that timed out may still have committed remotely. In that case use a unique
correlation key and a supported lookup or dispose of the test namespace.

The test can remove the selected file itself while the factory still owns cleanup for the
neighbor. A broad exception handler around deletion could also mask a permissions error. Make
only the already-removed case safe to repeat.

## Verify both exits

Run the [upload cases][fixtures-guide] together on one
worker. One file disappears during the action. The other must disappear during teardown. Now
interrupt setup after the first write. An extra file in the following case identifies the
missing owner. For remote cleanup, distinguish a documented already-deleted response from loss
of authorization.

See [pytest fixture semantics](https://docs.pytest.org/en/stable/how-to/fixtures.html) and
[async ownership][async-execution].

[test-stock-decision]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_stock_decision.py
[expectations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/expectations.py
[workflows]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/workflows.py
[kafka]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/kafka.py
[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[test-uploads]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/fixtures/test_uploads.py
[factories]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/factories.md#a-fixture-can-return-a-creator
[fixtures-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/fixtures/README.md
[async-execution]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/pytest/async-execution.md
