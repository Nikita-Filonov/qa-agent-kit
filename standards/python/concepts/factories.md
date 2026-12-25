---
rules:
  - Use a fixture factory when one case needs several independent instances.
---

# Which call should create a fresh object?

A chat needs two users. A test requesting the same `user` fixture through two dependency paths
ordinarily gets the same value. A different name on the receiving argument cannot create
another identity. Decide which object has to be new and who will release it.

## A client factory configures a connection

[python/projects/orders/clients/http/base.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/http/base.py#L11-L17)

```python
def build_http_client(base_url: str) -> httpx.Client:
    return httpx.Client(
        base_url=f"{base_url.rstrip('/')}/api/v1/",
        timeout=settings.request_timeout_seconds,
        event_hooks={"response": [_log_response]},
        trust_env=False,
    )
```

The [Orders factory][base] applies
the API prefix, timeout and hooks. A
[fixture][http] chooses the service and
the lifetime.

[python/projects/orders/fixtures/http.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/http.py#L17-L20)

```python
@pytest.fixture(scope="session")
def warehouse_client() -> Iterator[WarehouseHTTPClient]:
    with build_http_client(settings.warehouse_base_url) as client:
        yield WarehouseHTTPClient(client)
```

The domain client borrows the session. If the factory closed it inside its own `with` block,
the first request from the test would fail. If every endpoint constructed a fresh client, a
case could silently lose shared session state. Keep the factory useful outside pytest. The
[HTTP exercise][orders] passes a controlled
transport explicitly.

## Two known actors

[Chat registration][users] shares an HTTP
session. Each named fixture calls the registration function once.

[python/projects/chat/fixtures/users.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/fixtures/users.py#L29-L36)

```python
@pytest.fixture
async def sender(users_client: UsersHTTPClient) -> User:
    return await _register(users_client, "Ada")


@pytest.fixture
async def receiver(users_client: UsersHTTPClient) -> User:
    return await _register(users_client, "Grace")
```

The registration calls share one client and return distinct users. If the server also sets a
login cookie, verify which identity subsequent calls actually use. Separate cookie jars may be
necessary even when the two response IDs differ.

## A fixture can return a creator

The [upload exercise][test-uploads] needs a
variable number of files. The fixture yields a function. Each invocation creates a file. The
fixture keeps the cleanup stack for every path, including one the test deletes itself.

[python/concepts/fixtures/test_uploads.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/fixtures/test_uploads.py#L32-L38)

```python
    selected = create_upload(content)
    neighbor = create_upload(content)

    selected.unlink()

    assert not selected.exists()
    assert neighbor.read_bytes() == content
```

This distinction matters when the second acquisition fails. The test may never assign its
second local variable. The fixture still owns the first path. See
[how the factory registers releases][fixtures].

| Need                             | Starting design                                          | Check before sharing                          |
| -------------------------------- | -------------------------------------------------------- | --------------------------------------------- |
| One immutable request            | Construct it locally or use a [builder][builders]        | Does it create any external state?            |
| One warehouse session per worker | Factory plus a wider-scoped fixture                      | Can identities or cookies leak between cases? |
| Two named chat participants      | Separate actor fixtures using a common creation function | Are the IDs and credentials distinct?         |
| A variable number of records     | Function-scoped creator with tracked releases            | Can a later failure strand earlier records?   |
| One predefined variant per test  | [Parametrized fixture][parametrization]                  | Is each row independently selectable?         |

## Check identity before testing permissions

For an owner and visitor, acquire both accounts before switching credentials. Record the
owner's object ID once. Confirm that the owner can read it, then send the same target using
the visitor's credentials. A factory that changes both the actor and the target can make a
simple missing object look like correct authorization.

A common creation function can live beside a pair of short named fixtures. Introduce a factory
class only if the caller needs persistent state or several related operations. A closure and a
cleanup stack often cover the whole lifetime.

[base]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/http/base.py
[http]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/http.py
[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/http/orders.py
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/fixtures/users.py
[test-uploads]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/fixtures/test_uploads.py
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/fixtures.md#several-acquisitions-in-one-case
[builders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/builders.md
[parametrization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/pytest/parametrization.md
