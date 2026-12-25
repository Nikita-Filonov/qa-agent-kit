# What does a pytest worker really share?

A session fixture is local to its pytest worker process. An external database, room or topic
can still be shared by every worker and by another CI run. Identify both lifetimes before
deciding how to generate names.

[python/concepts/parallelism/test_keys.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/parallelism/test_keys.py#L6-L8)

```python
@pytest.fixture
def sku(testrun_uid: str, worker_id: str) -> str:
    return f"TEA-{testrun_uid}-{worker_id}-{uuid4().hex}"
```

The run ID separates executions. The worker name separates processes. The UUID separates cases
on the same worker. This is a file name in a local exercise. For a 32-character run ID and
`gw0` it spans 73 characters, including lowercase letters.

[Orders accepts][base] at most 64 uppercase
letters, digits and allowed separators, starting with a letter or digit. Truncating the
example could cut off the very suffix that separates cases. The
[project fixture][products] uses `TEA-`
plus 32 uppercase hexadecimal characters. Keep the worker and run ID in diagnostics when they
add no value to the product key.

[python/projects/orders/fixtures/products.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py#L12-L14)

```python
@pytest.fixture
def sku() -> str:
    return f"TEA-{uuid4().hex.upper()}"
```

## Verify isolation under reuse

Run the [parallelism exercise][parallelism-guide] with
`python -m pytest -q parallelism -n 2` from the
[concept root][concepts-guide]. Each of four cases opens a file
in exclusive mode. With two workers, at least one must run a second case. A key containing
only the run and worker IDs will collide on that second use. Workers have separate temporary
directories, so a pass here says nothing about cross-worker collisions in one database. To
test a real distributed store, run overlapping cases against a dedicated namespace and check
for cross-run effects.

For [Chat][chat-guide], two users with unique IDs can
still see the same history and join events. Run on an isolated server with sequential
conversations. A worker-scoped socket fixture alone cannot partition the room.

See
[xdist worker identity and session fixtures](https://pytest-xdist.readthedocs.io/en/stable/how-to.html).
Preserve [worker-specific artifacts][ci] and clean up only keys owned by
the attempt.

[base]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/schema/base.py
[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
[parallelism-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/parallelism/README.md
[concepts-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/README.md
[chat-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/README.md
[ci]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/integrations/ci.md
