# Which boundary should a double control?

A stub supplies a controlled answer. A call log records what the application actually
requested. Choose each capability for a reason. A perfectly realistic response can hide a
request to the wrong resource.

## Work back from the defect

| Claim                                    | Replace                                    | Retain                                             |
| ---------------------------------------- | ------------------------------------------ | -------------------------------------------------- |
| Bad pricing data maps to a gateway error | Pricing response                           | Handler and price parsing                          |
| Invalid quantity never requests a price  | Pricing endpoint with an observable double | Validation and outbound call path                  |
| Deletion refreshes the UI                | Tasks API                                  | JavaScript, event handler, network request and DOM |
| The warehouse consumes a record          | Upstream producer if needed                | Broker and consumer                                |

Configure the double before the first relevant request. A page may fetch on navigation. A
worker may consume on startup. Decide how unmatched traffic is handled. Passing an unmatched
request through to a live endpoint changes both isolation and safety.

## Diagnose a false pass

If a cache is allowed, a second quote can legitimately cause zero upstream calls. Start with a
cold cache for a lookup guarantee. For a cache-hit guarantee, warm it with a known value,
isolate the recorded requests for the second read, then compare that result and the additional
call count. Pick the
[end of observation][isolation] before resetting
the journal.

A [stateful UI double][tasks] can retain
writes for a later read. Keep expected survivor IDs outside that store. Computing the expected
list from its post-action contents would allow the same wrong deletion on both sides.

Compare an [HTTP transport double][mocks] with
[browser routing][browser-lifecycle]. Try a duplicate request and inspect
which check detects it.

[isolation]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/levels/isolation.md#decide-when-counting-is-complete
[tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/mocks/tasks.py
[mocks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/mocks.md
[browser-lifecycle]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/browser-lifecycle.md
