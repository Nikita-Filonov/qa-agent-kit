# Test a gRPC operation

Use `python-write-grpc-tests`.

Cover [RPC] from [proto file] with a successful call and [contractual rejection]. Use the
project's generated client and a deadline. Check presence where the schema supports it.
Distinguish an application rejection from an RPC failure and verify the contractual status.
Clean up created records. Report the selected cases and which calls reached the service.
