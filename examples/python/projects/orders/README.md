# Orders · Kafka and HTTP

The [orders lab](https://github.com/Nikita-Filonov/async-orders-lab) runs two
services, Kafka and PostgreSQL. Pick a boundary with a pytest marker.

| Marker                                                         | Action                                                  | Observation                                            |
| -------------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------ |
| [producing](tests/orders/test_create_order.py)                 | POST an order                                           | Topic, key and payload of `order.created`              |
| [consuming](tests/warehouse/test_reservation.py)               | Publish `order.created`                                 | Reservation and remaining stock over HTTP              |
| [processing](tests/warehouse/test_stock_decision.py)           | Publish `order.created`                                 | First correlated decision across both stock topics     |
| [e2e](tests/orders/test_order_fulfillment.py)                  | POST an order                                           | Final order, reservation and stock over HTTP           |
| [idempotency](tests/warehouse/test_reservation_idempotency.py) | Replay the same order with the same or a fresh event ID | One unchanged reservation and no extra stock deduction |

The [stock cases](testdata/products.py) cover a regular sale, the last item, insufficient
stock and a missing SKU. Each case gets a unique SKU. The [builders](builders/events.py)
map test inputs to events and preserve the order identity on replay.
`-m regression` selects all 15 cases. The six `consuming` cases include both replays.

## Run locally

Run these commands from this directory with ports 8011, 8012, 19092 and 5443 free.
Use the Compose project name `qa-kit-orders` only for this lab. Check that your shell
and local `.env` leave the [service addresses](config.py) at their loopback defaults.

```bash
git clone https://github.com/Nikita-Filonov/async-orders-lab.git target
git -C target switch --detach 2d8e1516f91ac68bfef1909bd952eb1cc13974b9
docker compose -p qa-kit-orders -f target/docker-compose.yaml up --build --wait \
  --wait-timeout 150 http-orders http-warehouse kafka-orders kafka-warehouse

mkdir -p allure-results
results=$(mktemp -d allure-results/run.XXXXXXXX)
echo "Allure results in $results"
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt \
  python -m pytest -n 4 -q --alluredir="${results:?}"
```

Append `-m idempotency` to run just the two replay cases. For each rerun, start
at the `mktemp` command so all four workers share a fresh results directory.
When finished, remove this example’s services and volumes.

```bash
docker compose -p qa-kit-orders -f target/docker-compose.yaml down --volumes
```

## Why wait for the commit?

Immediately after a replay, the old reservation can still be visible because the
warehouse has yet to read the record. For a valid replay, the warehouse commits the
next offset after its database transaction. The [observer](workflows/offsets.py) waits
for that partition’s committed position to pass the replay offset. The consumer also
commits past malformed records, so the [test](tests/warehouse/test_reservation_idempotency.py)
replays a known valid order and [checks the reservation and stock](expectations/warehouse.py)
again after the commit.

For event assertions, the [consumer](clients/kafka/consumer.py) records each partition’s
end offset before the action. The reader matches on key **or** payload ID so a
broken key still reaches the [assertions](expectations/events.py).

Adapted from [async-orders-tests](https://github.com/Nikita-Filonov/async-orders-tests/tree/c502dfd2fc9005f1c430e5059d17fa8388845b77).
