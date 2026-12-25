# Which Kafka observation proves the operation finished?

The producer delivery report, the record observed by a test, a group’s committed position and
a warehouse reservation describe four different facts. Pick the one that can expose the
defect. See the [Orders boundary map][orders-guide].

## Before publication

For a test of HTTP producing an event, obtain a position on every relevant partition before
the HTTP call. Resolve the current end explicitly. Waiting until the first poll to choose
“latest” may put a fast record behind the observer.

[python/projects/orders/clients/kafka/consumer.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/kafka/consumer.py#L33-L51)

```python
def _starting_offsets(consumer: Consumer, topics: tuple[str, ...]) -> list[TopicPartition]:
    """Snapshot every partition before the action. Resolving 'latest' on first poll can miss the event."""
    timeout = settings.request_timeout_seconds
    metadata = consumer.list_topics(timeout=timeout)
    offsets = []
    for topic in topics:
        info = metadata.topics.get(topic)
        if not info or info.error or not info.partitions:
            raise RuntimeError(f"Kafka topic is unavailable: {topic}")
        for partition in info.partitions:
            _, high = consumer.get_watermark_offsets(
                TopicPartition(topic, partition), timeout=timeout
            )
            offsets.append(TopicPartition(topic, partition, high))

    allure.attach(
        str(offsets), name="Kafka starting offsets", attachment_type=allure.attachment_type.TEXT
    )
    return offsets
```

The [consumer][consumer] assigns
these offsets. This assumes stable partitions during the case. A subscription-based consumer
instead needs an established assignment and a plan for rebalances. A unique group prevents
accidental competition with other readers. It does not filter their records.

## Separate matching from validation

The [observer][events] recognizes the
key **or** the payload order ID. The
[assertions][expectations-events] check both.
Filtering on perfect agreement would hide a bad key behind a timeout. If neither field
identifies the order, report that limitation along with positions and skipped counts.

For a stock decision, observe both accepted and rejected topics. Return the first correlated
record the reader observes. Kafka supplies no global ordering across those topics. If the
contract also forbids conflicting decisions, a one-record check alone cannot establish
exclusivity.

## Decide what to do with a suspicious record

[python/projects/orders/workflows/events.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/events.py#L13-L21)

```python
def _matches_order(message: Message, order_id: str) -> bool:
    # Keep a broken key or a broken payload visible to the contract checks.
    if message.key() == order_id.encode():
        return True
    try:
        payload = json.loads(message.value() or b"")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False
    return isinstance(payload, dict) and payload.get("order_id") == order_id
```

| Key       | Payload order ID        | Decision                                           |
| --------- | ----------------------- | -------------------------------------------------- |
| Requested | Requested               | Validate the entire message                        |
| Requested | Different or malformed  | Return it and fail the payload check               |
| Different | Requested               | Return it and fail the key check                   |
| Different | Different or unreadable | Skip within the original budget and count the skip |

This policy assumes order identity is sufficiently selective for the observation. A second
delivery of the same order violates that assumption for identifying a particular publication.
Use the returned delivery position where the scenario needs to distinguish two records for the
same order.

The transport still owns broker errors. An idle poll and a message reporting an error require
different handling. A malformed record whose key and body both fail correlation cannot safely
be attributed to this order on a shared topic. A dedicated topic can support a stricter
malformed-record policy.

## After a second delivery

The [producer][producer] tracks
the callback for this send. Record the returned topic, partition and offset. For a replay at
offset 17, position 17 still permits the group to consume that record. A committed next
position of 18 has passed it.

[python/projects/orders/workflows/offsets.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/offsets.py#L8-L36)

```python
class OffsetObserver:
    def __init__(self, admin: KafkaAdminClient, group_id: str) -> None:
        self.admin = admin
        self.group_id = group_id

    @allure.step("Wait for the consumer group to commit past the replay")
    def wait_for_commit(self, delivery: Message) -> None:
        topic, index, offset = delivery.topic(), delivery.partition(), delivery.offset()
        if topic is None or index is None or offset is None:
            raise ValueError("Kafka delivery is missing the topic, partition or offset")

        partition = TopicPartition(topic, index)

        def read(timeout: float) -> int:
            return self.admin.committed_offset(self.group_id, partition, timeout)

        def pending(position: int) -> bool:
            return position <= offset

        committed = poll_while(
            read,
            pending,
            description=f"group {self.group_id} to commit past {topic}[{index}] offset {offset}",
        )
        allure.attach(
            f"{self.group_id} {topic}[{index}] replay={offset}, committed={committed}",
            name="Consumer group offsets",
            attachment_type=allure.attachment_type.TEXT,
        )
```

## What the warehouse actually commits

Read
[the consumer at the lab revision](https://github.com/Nikita-Filonov/async-orders-lab/blob/2d8e1516f91ac68bfef1909bd952eb1cc13974b9/infra/kafka/consumer.py#L31-L72).
The loop commits the next offset when `_process` returns normally. Two different paths return
normally.

| Record or handler outcome                        | Warehouse transaction       | Commit by this loop                    |
| ------------------------------------------------ | --------------------------- | -------------------------------------- |
| Valid input, including a recognized duplicate    | Completes before the return | Yes                                    |
| Invalid payload or key different from `order_id` | Skipped during decoding     | Yes                                    |
| Handler raises inside the transaction            | Fails                       | No commit for that record on this path |

A position of 18 establishes that the group passed 17. It cannot distinguish a duplicate
handled correctly from an invalid replay that never reached the handler. Both can leave stock
at seven.

Trace the [replay builder][builders-events] and
[publisher][orders] together.
They preserve the order ID, encode it as the key and either reuse the original envelope or
replace only its event ID. The first delivery establishes a real reservation. For the second,
wait on the **warehouse group** and the **partition returned for that send**. Compare the
verified reservation snapshot and stock after the group advances.

If accepting the second envelope is itself a requirement, add independent evidence of the
handler's decision, such as a correlated processing receipt where the service exposes one. A
producer acknowledgement, the observer's own position and a quiet topic cannot supply it. An
early commit or parallel handler may also require an application-level completion signal.

## Verify both layers

Start with the [scripted poll][kafka-guide]
to distinguish idle reads from broker errors. In the [Orders lab][orders-guide],
run `python -m pytest -m idempotency -q`. The
[two replay variants][test-reservation-idempotency]
keep the order ID fixed. One reuses the event ID and the other generates a new one.
Read the warehouse group’s [committed offsets](https://docs.confluent.io/platform/current/clients/confluent-kafka-python/html/index.html)
without resetting them.

[orders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/README.md
[consumer]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/kafka/consumer.py
[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/events.py
[expectations-events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/events.py
[producer]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/kafka/producer.py
[builders-events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/builders/events.py
[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/kafka/orders.py
[kafka-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/kafka/README.md
[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
