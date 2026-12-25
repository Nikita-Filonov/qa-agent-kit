from confluent_kafka import Consumer, KafkaException, Message
from pydantic import BaseModel, ConfigDict


class OrderCreated(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    order_id: int
    sku: str


class KafkaConsumerClient:
    def __init__(self, consumer: Consumer) -> None:
        self.consumer = consumer

    def poll(self, timeout: float) -> Message | None:
        record = self.consumer.poll(timeout)
        if record is None:
            return None
        error = record.error()
        if error is not None:
            raise KafkaException(error)
        return record


def decode_order_created(record: Message) -> OrderCreated:
    return OrderCreated.model_validate_json(record.value() or b"")
