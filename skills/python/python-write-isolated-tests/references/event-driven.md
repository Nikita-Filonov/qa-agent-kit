# Event-driven integration checks

Choose preparation from the behavior under test. To check event processing, publish through
the real event boundary and observe its result. To check an API filter, preparing rows
through an isolated repository may avoid irrelevant asynchronous dependencies.

Keep event identity and business IDs in typed fixtures. Use a unique correlation key and
observe only this test's state. Poll the observable API/state with a deadline and preserve
the last response for diagnostics. A fixed sleep does not establish completion.

Keep polling separate from pure domain assertions. Compare observed fields with the input
event or controlled seed model. Test deduplication/order only where the contract defines it.
Clean up owned records and consumers; isolate consumer groups and mock scenarios when tests
run concurrently. Do not reset a shared topic or database as ordinary per-test cleanup.
