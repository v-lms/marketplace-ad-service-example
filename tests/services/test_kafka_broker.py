from typing import Any

import pytest

from src.infrastructure.messaging.kafka_broker import KafkaMessageBroker


class FakeProducer:
    def __init__(self) -> None:
        self.sent: tuple[str, dict[str, Any], list[tuple[str, bytes]] | None] | None = None

    async def send_and_wait(
        self,
        topic: str,
        value: dict[str, Any],
        headers: list[tuple[str, bytes]] | None = None,
    ) -> None:
        self.sent = (topic, value, headers)


@pytest.mark.asyncio
async def test_kafka_broker_sends_trace_id_header() -> None:
    producer = FakeProducer()
    broker = KafkaMessageBroker(producer, "ads")  # type: ignore[arg-type]
    event = {"event": "ad.created", "payload": {"ad_id": 9}}

    await broker.send(event, "trace-kafka")

    assert producer.sent == (
        "ads",
        event,
        [("x-trace-id", b"trace-kafka")],
    )
