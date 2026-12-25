from uuid import UUID

import allure
import pytest

from builders.events import build_order_created, build_replayed_order_created
from clients.kafka.orders import OrdersKafkaProducer
from expectations.warehouse import ReservationExpectation
from testdata.orders import OrderCreatedData
from testdata.products import RESERVED, StockCase
from workflows.offsets import OffsetObserver


@pytest.mark.regression
@pytest.mark.warehouse
@pytest.mark.integration
@pytest.mark.consuming
@pytest.mark.idempotency
@allure.feature("Warehouse")
@allure.story("Reservation idempotency")
class TestReservationIdempotency:
    @pytest.mark.parametrize("stock_case", [RESERVED], ids=[RESERVED.name])
    @pytest.mark.usefixtures("prepare_stock")
    @allure.title("Replaying an order reserves stock only once [{param_id}]")
    def test_replay_order_created(
        self,
        sku: str,
        stock_case: StockCase,
        replay_event_id: UUID | None,
        orders_producer: OrdersKafkaProducer,
        reservation: ReservationExpectation,
        warehouse_offsets: OffsetObserver,
    ) -> None:
        order = OrderCreatedData(sku=sku, quantity=stock_case.quantity)
        event = build_order_created(order)

        orders_producer.publish_order_created(event)
        original = reservation.verify(event.order_id, order, stock_case)

        replay = build_replayed_order_created(event, event_id=replay_event_id)
        delivery = orders_producer.publish_order_created(replay)

        warehouse_offsets.wait_for_commit(delivery)
        reservation.verify_unchanged(original, remaining=stock_case.remaining)
