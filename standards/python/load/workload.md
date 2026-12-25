# What traffic will this script generate?

Choose the operation mix, target population, arrival assumptions, data distribution and
measurement window before selecting a Locust user count. Document the authorized environment,
maximum scope, stop conditions and how the generator itself will be monitored.

## Estimate a closed workload

[python/projects/chat-load/locustfile.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/locustfile.py#L7-L10)

```python
class ChatReader(HttpUser):
    host = settings.http_url
    wait_time = between(0.3, 0.8)
    tasks = [ReadProfileTasks]
```

This profile has one GET per steady-state task. The uniform delay between 0.3 and 0.8 seconds
averages 0.55 seconds. If a read plus local processing averages 0.05 seconds, 60 active
readers would imply roughly 60 / (0.55 + 0.05) = 100 reads per second in steady state. At 0.45
seconds per read the same population implies about 60 reads per second.

These are planning estimates. Startup requests, scheduling and latency variation affect
achieved traffic. A fixed user count lets throughput fall as response times grow. If the
requirement concerns independent arrivals, measure scheduled and achieved arrivals explicitly.

## Keep the experiment interpretable

Separate ramp-up, steady traffic and recovery. Registration is part of this script’s measured
traffic. Decide whether startup belongs in the business objective. A frequently re-entered
task set changes the write fraction. Task weights describe selection frequency and do not
directly promise a request ratio when tasks issue different numbers of requests.

Run the [two-user smoke][chat-load-guide] to check
wiring and classification. Five seconds cannot establish a capacity limit. Inspect
[per-operation metrics][metrics] before increasing load.

[chat-load-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/README.md
[metrics]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/load/metrics.md
