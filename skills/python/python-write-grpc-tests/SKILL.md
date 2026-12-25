---
name: python-write-grpc-tests
description: "Write Python gRPC integration tests against generated protobuf services with pytest, including precise RPC failures, field presence and streaming behavior."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Test a gRPC contract in Python

Locate the service definition, generated imports, generation command and installed
grpcio/protobuf versions. Trace a sibling RPC through the channel and fixture teardown.
Use the project's generation step for missing or stale bindings. Keep generated files
untouched by hand.

## Exercise the service boundary

Use a real channel for an integration case. Preserve the project's blocking or `grpc.aio`
stack, metadata, credentials and interceptors. Put the deadline on the call.
See [client responsibilities](standards/python/concepts/clients/grpc.md) and the
[Courses methods](examples/python/projects/courses/clients/courses/client.py).

Prepare an entity with known fields. Follow the [course fixture](examples/python/projects/courses/fixtures/courses.py)
to protect cleanup as soon as the ID is usable, even if setup fails before `yield`.
Close the channel after dependent resources are released. For async fixtures, verify
[event loop ownership](standards/python/pytest/async-execution.md).

## Choose the observation

- **Success.** Compare identity and contract fields with the submitted data. Use presence
  checks only where the protobuf schema exposes presence. Check the selected `oneof` arm,
  enum values and repeated-field order where guaranteed.
- **Failure.** Separate an [unhealthy reply](examples/python/concepts/clients/grpc/test_health.py)
  from an RPC error. Limit `pytest.raises` to the RPC and inspect the exact gRPC status. In the
  [Courses cases](examples/python/projects/courses/tests/courses/test_courses.py) a missing
  ID and an unspecified level exercise different branches. Match details only if contractual.
- **Stream.** Bound reads, surface terminal status, distinguish normal exhaustion from
  early termination and cancel unfinished work during cleanup. For a server stream, include
  iteration in the error check since creating the iterator can succeed before the RPC fails.

Run the selected cases against a ready service. Record the status and effect observed.
If only generation or collection ran, identify the outstanding RPC check.
