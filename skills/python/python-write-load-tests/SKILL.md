---
name: python-write-load-tests
description: "Design Python Locust workloads, implement instrumented user journeys and evaluate load-test results against an agreed traffic profile."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Build a measurable Locust scenario

Establish the target environment, allowed traffic, duration, stop conditions and acceptance
criteria. Check the effective host after configuration and environment overrides.
Pin a loopback host for local smoke runs. Require an approved target and traffic limits
for any wider run.

## Choose the workload

Translate the user journey into a [workload model](standards/python/load/workload.md).
Define population, pacing, operation mix, ramp, warm-up and measurement interval. Task
weights express relative selection probabilities. In a closed model, users can generate
less traffic as responses slow down. Record both configured and achieved load.

Plan [scenario data](standards/python/load/scenarios.md) across workers. Separate bulk
seeding from measured requests.
In the [profile reader](examples/python/projects/chat-load/scenarios/read_profile.py),
registration happens once per user and is recorded separately. Failed registration
stops that user before a read can use a missing identity.

Treat generated IDs as opaque. Check presence, uniqueness and format only as the
contract requires. Encode an ID as one path segment when building a URL and compare
the returned identity with the original value.

## Check the measurements

Use [instrumented clients](standards/python/load/clients.md) with stable operation names.
For non-HTTP calls, record one request event per operation. Follow the
[profile checks](examples/python/projects/chat-load/checks/users.py) to classify an HTTP
success with the wrong identity as a failure while the response context is open.

Run a [bounded local smoke profile](examples/python/projects/chat-load/README.md) first.
Verify operation counts and [metric grouping](standards/python/load/metrics.md).
Separate [transport failures](examples/python/projects/chat-load/tests/test_http.py)
from HTTP refusals. A run with registrations and no reads cannot verify profile retrieval.
Check generator headroom and data contention before attributing a bottleneck to the service.

Compare equivalent steady intervals. Report percentiles per operation, throughput, failures,
duration and workload settings. Measure end-to-end latency directly. Keep a smoke result
separate from a capacity claim.
