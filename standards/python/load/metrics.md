# What can the measurements support?

Group samples by operation and outcome. A stable template such as `/api/users/{id}` keeps
individual UUIDs out of the statistics table. Preserve distinct rows for operations with
different latency targets. A combined percentile can hide a slow minority path.

## Read the evidence together

| Observation                             | Interpretation to check                                                            |
| --------------------------------------- | ---------------------------------------------------------------------------------- |
| No errors and no reads                  | Registration failed, no users started or work never reached the measured operation |
| Lower latency with fewer active readers | Failed users may have dropped out                                                  |
| A healthy aggregated median             | Inspect the tail and failure rate by operation                                     |
| Every GET has a different name          | The concrete ID leaked into the statistics key                                     |
| High generator CPU with flat traffic    | Measure client-side validation and scheduling before blaming the service           |

Use the [reader checks][users] to
classify incorrect 200 responses. A failure rate of zero needs a denominator. Include achieved
request counts, duration, active users, stage and error categories. For multiple workers,
combine compatible samples or histograms. Averaging worker percentiles does not give the
percentile of the whole population.

## Verify the reporting path

Return a malformed response for one controlled read. Check the failed request category and
process exit. A live run also needs a specific service objective and a minimum valid sample.
The [smoke command][chat-load-guide] checks that the
script can operate. It has no latency threshold.

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/checks/users.py
[chat-load-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/README.md
