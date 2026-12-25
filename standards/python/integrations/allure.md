# Where should Allure steps live?

Open a failed result without reading the source. A useful tree shows the operation, the first
unexpected fact and the data needed to diagnose it. Keep domain steps on the reusable
operations that supply that information.

## Choose the owner

| Evidence                   | Owner in the examples               |
| -------------------------- | ----------------------------------- |
| Business story and variant | Test class, method and parameter ID |
| Meaningful user action     | Component or domain client          |
| Multi-read result          | Expectation or reader               |
| Actual field mismatch      | Assertion                           |
| Exchange or screenshot     | Transport hook or browser fixture   |

Look at the calls in the
[replay test][test-reservation-idempotency].
They already identify the first reservation, replay, commit and final check. A second set of
generic steps around those calls adds scrolling. A scenario-level step can help when it
distinguishes two actors making otherwise identical requests.

## Keep a polling failure readable

[python/projects/orders/tools/reporting.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tools/reporting.py#L37-L43)

```python
def report_http(response: httpx.Response) -> None:
    poll = _http_poll.get()
    if poll is None:
        _attach_http(response)
        return
    poll.attempts += 1
    poll.last = response
```

The surrounding context records the count and attaches the last exchange even when the check
fails. A first-call connection failure may have no response. Retain its transport error. Check
[data exposure][reporting] for both decorator arguments and attachments.

Run with the installed adapter and a fresh `--alluredir`. Inspect a passing and a deliberately
failing parameter. Ensure unique titles, the original assertion message and no stale
artifacts. [Allure’s pytest reference](https://allurereport.org/docs/pytest-reference/)
describes supported metadata and step APIs.

[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/reporting.md
