# How do you distinguish an idle consumer from a broker error?

`KafkaConsumerClient` polls once and preserves the record, including its key and offsets.
Only `decode_order_created` knows the payload shape. The tests script the Confluent client
without a broker.

[Implementation](orders.py) · [Test](test_records.py) · [Full project][consumer]

Run from `examples/python/concepts` after [setup](../../SETUP.md).

```bash
python -m pytest -q clients/kafka
```

**Try it.** Return `None` on a record error. The unknown-topic test now misses an
exception. In the full suite this would look like a timeout.

[consumer]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/kafka/consumer.py
