# Did the service report a problem or did the RPC fail?

`HealthClient` passes a generated request and a deadline to `HealthStub`. A `NOT_SERVING`
reply carries a valid response. A failed call raises `RpcError`. The test replaces the
channel beneath the generated stub.

[Implementation](health.py) · [Test](test_health.py) · [Full project][client]

Run from `examples/python/concepts` after [setup](../../SETUP.md).

```bash
python -m pytest -q clients/grpc
```

**Try it.** Remove the deadline or send an empty service name. The call assertion shows
which argument changed.

[client]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/clients/courses/client.py
