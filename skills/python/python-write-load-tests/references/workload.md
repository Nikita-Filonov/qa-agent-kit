# Workload interpretation

State whether the model is closed (users wait for responses) or arrival-rate oriented.
In a closed model, rising latency can reduce achieved RPS even when user count is unchanged.
Task weights are relative execution probabilities, not a guaranteed RPS distribution.

Report both configured and achieved load, warm-up/measurement periods, latency distribution,
error classification and relevant resource metrics. Compare p95/p99 with the agreed target;
an average alone can hide a slow tail. Do not derive end-to-end percentiles by adding
percentiles of individual operations.

Check generator capacity, dataset contention, retry amplification and instrumentation
before attributing a limit to the service. Keep seed traffic and report uploads outside the
measurement unless explicitly included in the model. Preserve config and seed plan with
the results so another engineer can reproduce the workload.
