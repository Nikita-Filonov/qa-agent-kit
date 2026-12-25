# Test an HTTP operation

Use `go-write-api-tests`.

Implement [HTTP scenario] from [contract]. Reuse the Go runner and typed client. Preserve
request field presence and expose refusals separately from transport errors. Verify the
status, payload and any persisted effect. Register the case where required, run uncached
and report the subtest name, result and cleanup.
