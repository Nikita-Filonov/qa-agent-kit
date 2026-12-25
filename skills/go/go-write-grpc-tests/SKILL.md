---
name: go-write-grpc-tests
description: "Write Go gRPC integration tests with generated protobuf clients, Axiom fixtures, scoped credentials, status checks and bounded unary or streaming calls."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: go
  framework: axiom
---

# Test a gRPC service in Go

Read the service definition and a sibling test. Identify generated imports, regeneration
command, method cardinality and module versions. Use the project's generated types.
Generate missing or stale bindings with the project's tooling.

## Scope the connection and identity

Follow the [transport resource](examples/go/projects/users/resources/transport.go)
into the [typed client](examples/go/projects/users/clients/grpcclients/users.go).
Share a connection only when its configuration supports all callers. Keep credentials
and request metadata specific to the actor. In the [metadata test](examples/go/concepts/clients/grpc_test.go),
the parent already has credentials. Verify one intended identity on the outgoing call
and leave the parent intact. Close the connection after its dependents finish.

For Axiom, register the method, bind tools before use and obtain identity through
[attempt fixtures](standards/go/concepts/fixtures.md). Pass the caller's context to the
RPC. Inspect [deadline ownership](standards/go/concepts/contexts.md) before reusing
the same context for cleanup.

## Check the protocol branch

- **Success.** Verify the RPC result and required message presence before reading scalars.
  In the [Users checks](examples/go/projects/users/assertions/users.go), a missing profile
  must fail before any default getter can satisfy a comparison. Check `oneof` selection
  and repeated values according to the [protobuf contract](standards/go/transport/grpc.md).
- **Failure.** Check `status.Code(err)` and contractual details or trailers. Distinguish
  client cancellation from a server rejection. For a refused mutation, verify protected state.
- **Stream.** Keep the context alive for consumption. Bound receives, check expected
  messages and terminal status, and cancel unfinished calls. Let workers return errors
  to the test goroutine for fatal checks.

Run formatting, vet and the selected cases with `-count=1`. Confirm the RPC reached the
intended service and identify any verification limited to compilation.
