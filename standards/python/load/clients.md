# Can an HTTP 200 count as a failed load request?

If the server returns a valid profile for another user, HTTP status alone calls the read a
success. Keep the Locust response context open until the relevant domain check has classified
that sample.

[python/projects/chat-load/clients/http/base.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/clients/http/base.py#L9-L14)

```python
    def request(
        self, method: str, path: str, *, route: str, body: dict[str, object] | None = None
    ) -> ResponseContextManager:
        return self._client.request(
            method, path, json=body, name=route, catch_response=True, timeout=self._timeout
        )
```

The transport receives the virtual user’s session and timeout. The
[domain client][client]
supplies the concrete UUID path and stable statistics name. The
[scenario][read-profile] enters the
response context and calls the checker before it exits.

## Validate only what the workload promises

1. Check for a [transport error][http-check] before comparing HTTP status. Locust can
   expose a timeout with status zero. Group failures by exception type to distinguish
   timeouts from refused connections without logging request URLs. For a completed
   exchange, check status before parsing the profile.
2. Turn invalid data into a stable failure category. Avoid unbounded labels containing IDs or
   bodies.
3. Compare registration against the requested identity. Retain the validated server-assigned
   creation time.
4. Compare each read with that user’s snapshot. A different account with the correct shape
   must still fail.

A separate HTTPX call bypasses the virtual user’s instrumented session. A comparison after
context exit can leave a successful sample behind even when the task fails. A
correctness-heavy check can also saturate the generator. Measure its cost before
extrapolating.

Verify with a controlled server returning a wrong username under 200. Inspect the failed GET
row and the process exit, then restore the server. See
[Locust requests](https://docs.locust.io/en/stable/writing-a-locustfile.html) and
[metric interpretation][metrics].

[http-check]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/checks/http.py
[client]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/clients/http/users/client.py
[read-profile]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/scenarios/read_profile.py
[metrics]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/load/metrics.md
