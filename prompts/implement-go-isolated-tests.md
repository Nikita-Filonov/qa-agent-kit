# Isolate a dependency

Use `go-write-isolated-tests`.

Exercise [Go operation] with [dependency] replaced at [boundary]. Preserve the real
decision. Record calls in a success case and in [failure case]. Verify the returned
result or error and any work that must stop. Run uncached, confirm goroutines and owned
resources are released and state which behavior remains untested.
