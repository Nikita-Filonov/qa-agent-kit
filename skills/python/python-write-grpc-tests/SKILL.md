---
name: python-write-grpc-tests
description: "Write Python gRPC tests from protobuf contracts using generated messages, service clients, pytest fixtures and gRPC error assertions."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Write Python gRPC tests

Read the relevant .proto contracts, generation command, generated import layout, service
client, fixtures and neighboring assertions. Use installed grpc/protobuf versions. Do not
edit generated files; regenerate them using the project command when contracts change.

## Define the boundary

For API integration tests, call the running service through its gRPC channel. Directly
calling a servicer method tests a different boundary. Determine synchronous or grpc.aio
usage and preserve it through clients, fixtures and teardown.

Reuse the channel builder for target, credentials, metadata, deadlines and interceptors.
Expose typed RPC methods in the service client and keep business expectations in assertions.
Account for protobuf presence, defaults, enums, repeated fields and timestamps according
to the contract; do not assume protobuf validation behaves like a Pydantic JSON model.

Prepare test-owned entities. Own and close the channel explicitly. A shared database reset
requires an isolated instance or schema per concurrent worker; do not enable parallelism
against a single resettable store.

## Verify outcomes

Check relevant response fields against request data or accepted requirements. Use
pytest.raises with grpc.RpcError (or the async error type) and verify the precise StatusCode
for negative calls. Add details/metadata checks only when they are part of the contract.
For mutations, verify the resulting observable state when appropriate.

Run contract generation checks if affected, then the focused tests against a ready service.
Report the command and failure phase. Streaming tests also need bounded reads, cancellation
and stream cleanup; do not treat them as unary calls with a different return annotation.
