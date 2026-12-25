# What should survive a failed exchange?

Start with a question the on-call reader can answer from a failed result. Did the POST reach
the expected route? Which partition and offset contained the record? Was this the first
observation or the fifteenth?

| Failure        | Preserve                                                | Avoid                                           |
| -------------- | ------------------------------------------------------- | ----------------------------------------------- |
| HTTP refusal   | Method, safe route, status, selected error code         | Full query, cookies and arbitrary response body |
| Event mismatch | Topic, partition, offset, sanitized business identity   | Entire topic history                            |
| Poll timeout   | Budget, attempts and final relevant state               | One identical attachment per read               |
| UI assertion   | Test and browser identity, approved screenshot or trace | Reused filenames or unreviewed private data     |

## Bound the output

[Orders reporting][reporting] collects a
final response and attempt count inside a context. The token is reset in a finally block.
Build a separate summary per observation. A mutable object passed into concurrent tasks can
still be shared.

The lab attaches complete synthetic exchanges. Establish a separate allowlist before applying
that policy to a real environment. The
[reporting exercise][reporting-guide] uses method, path
and status. If a path itself contains a secret, substitute the route template.

## Inspect both destinations

Trigger a controlled refusal. Inspect the failure message, captured logs and the resulting
report attachment. An innocent title can accompany an unsafe raw argument. Keep reporting
failures from replacing the original assertion. See
[Allure step design][allure].

[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/reporting.py
[reporting-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/reporting/README.md
[allure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/integrations/allure.md
