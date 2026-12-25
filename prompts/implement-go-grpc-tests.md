# Test a gRPC operation

Use `go-write-grpc-tests`.

Test [RPC] from [proto file] with the project's generated client. Scope credentials and
deadlines to each call. Verify [expected message or refusal], including presence and
terminal status where applicable. Register the case in the existing suite. Run uncached
and report service evidence, cleanup and any checks limited to compilation.
