# What belongs in a client?

A client should preserve the observation the test needs. Work backwards from the assertion. If
a test must inspect a refusal, keep its status and details. If it must correlate an event,
retain the key, partition and payload.

| Boundary                  | Low-level responsibility           | Domain operation              | Outside the client                     |
| ------------------------- | ---------------------------------- | ----------------------------- | -------------------------------------- |
| [HTTP](http.md)           | Session, headers, timeout, hooks   | Construct an endpoint request | Status expectation and business effect |
| [gRPC](grpc.md)           | Channel and call options           | Invoke a generated method     | Decide which refusals are correct      |
| [WebSocket](websocket.md) | Connection and bounded message I/O | Encode or decode one message  | Coordinate participants                |
| [Kafka](kafka.md)         | Delivery callbacks and polling     | Choose topic, key and schema  | Correlate, wait and check processing   |

## Choose how to compose it

The [HTTP example](../../../../examples/python/concepts/clients/http/orders.py) gives a domain
client an existing HTTPX session. The session owner closes it. The
[gRPC example](../../../../examples/python/concepts/clients/grpc/health.py) accepts a
generated stub directly. A base class is useful for shared execution policy. Do not add one
solely to reproduce the same method name as the underlying library.

A factory creates configured capabilities. A builder maps data. A fixture chooses the
lifetime. A [workflow](../workflows.md) sequences operations. Verify the boundaries by sending
a deliberately rejected input and confirming the caller can still inspect the original result.
