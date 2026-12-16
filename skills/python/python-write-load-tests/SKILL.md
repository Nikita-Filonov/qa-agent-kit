---
name: python-write-load-tests
description: "Build Python Locust scenarios with reusable clients, data seeding, workload profiles and measurable acceptance criteria. Use for load-test development and analysis."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Write Python load tests

Read the workload requirement, existing Locust entry points, client instrumentation, seed
builders, configuration and report workflow. Establish the target environment, permitted
load envelope and stop conditions before running traffic beyond a local smoke test.

## Define what is measured

Specify user journeys, operation weights, data distribution, pacing/think time, concurrency,
ramp, duration and acceptance criteria. Ground the profile in requirements or observed
traffic; do not invent production targets. Separate VUs, arrival rate and achieved RPS.
Read [workload interpretation](references/workload.md) when designing or comparing profiles.

Reuse domain clients and ensure requests are recorded in Locust statistics, including
non-HTTP transports. A client call that succeeds without reporting timing/error events is
not a useful load measurement. Check how business failures are classified.

Prepare data through the existing seeding layer. Keep seed creation outside the measured
interval unless creation itself is the workload. Preserve IDs and relationships in typed
seed results. Avoid multiple workers creating the same shared dataset or reusing exclusive
entities concurrently.

## Verify progressively

First run a bounded local smoke profile to verify metrics and scenario correctness. Only
run the authorized load envelope on the chosen environment. Record code/config versions,
data volume, duration, achieved load, error types and latency percentiles.

Compare results only when environments and workload definitions are comparable. A smoke
run validates execution; it does not establish capacity. Return reproducible commands,
artifacts, interpretation and limitations without claiming a performance improvement from
one uncontrolled run.
