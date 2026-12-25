from unittest.mock import Mock

import pytest
from confluent_kafka import Consumer, KafkaError, KafkaException, Message

from clients.kafka.orders import KafkaConsumerClient, OrderCreated, decode_order_created


def test_empty_poll_then_order() -> None:
    consumer = Mock(spec=Consumer)
    record = Mock(spec=Message)
    record.error.return_value = None
    record.value.return_value = b'{"order_id":42,"sku":"TEA"}'
    record.key.return_value = b"42"
    consumer.poll.side_effect = [None, record]
    client = KafkaConsumerClient(consumer)

    assert client.poll(timeout=0.2) is None
    message = client.poll(timeout=0.2)

    assert message is not None
    assert message.key() == b"42"
    assert decode_order_created(message) == OrderCreated(order_id=42, sku="TEA")


def test_broker_failure_is_not_an_empty_poll() -> None:
    consumer = Mock(spec=Consumer)
    consumer.poll.return_value.error.return_value = KafkaError(KafkaError.UNKNOWN_TOPIC_OR_PART)

    with pytest.raises(KafkaException):
        KafkaConsumerClient(consumer).poll(timeout=0.2)
