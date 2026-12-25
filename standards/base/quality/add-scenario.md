# Add one case without widening the wrong tests

An empty shelf and an unknown product both prevent a sale. Should they yield the same
rejection? The [Orders matrix][products]
already covers the last available item, a positive but insufficient balance and an unknown
SKU. It has no existing product **starting** at zero.

## Name the defect before the row

The [stock fixture][fixtures-products] creates a
product whenever an initial value was supplied.

[python/projects/orders/fixtures/products.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py#L22-L27)

```python
@pytest.fixture
def prepare_stock(sku: str, stock_case: StockCase, warehouse_client: WarehouseHTTPClient) -> None:
    if stock_case.initial is not None:
        product = ProductSchema(sku=sku, available=stock_case.initial)
        response = warehouse_client.create_product(product)
        verify_product_created(response, product)
```

Changing that guard to `if stock_case.initial` would lose a real product whose available
quantity is zero. All four existing inputs would take the same branches as before. The
`last-item` row reaches zero only **after** the purchase.

## Trace the additional row

To cover an existing product with no stock, add a fifth row to `STOCK_CASES`.

| Field       | Proposed value       | Why it matters                                 |
| ----------- | -------------------- | ---------------------------------------------- |
| `name`      | `empty-stock`        | Stable collection and reporting identity       |
| `initial`   | `0`                  | Create a product and verify zero available     |
| `quantity`  | `1`                  | A valid order that stock cannot satisfy        |
| `remaining` | `0`                  | Expect a readable product with zero units      |
| `reason`    | `INSUFFICIENT_STOCK` | Distinguish a known product from `UNKNOWN_SKU` |

The [product model][warehouse] permits
zero. The [order quantity][base] starts at
one. Sending zero in the order would move the fault to input validation.

## Check who inherits the change

In Orders, `stock_case` is a parametrized fixture. Adding one row to its source affects three
different observations.

| Selection                                | Current | With the row | Evidence for the new variant                                   |
| ---------------------------------------- | ------- | ------------ | -------------------------------------------------------------- |
| [Reservation][test-reservation]          | 4       | 5            | Rejection for the right reason and an existing empty product   |
| [Stock publication][test-stock-decision] | 4       | 5            | Correlated rejection event                                     |
| [Fulfillment][test-order-fulfillment]    | 4       | 5            | Customer sees a final rejection consistent with inventory      |
| [Replay][test-reservation-idempotency]   | 2       | 2            | Direct parameter override still selects only the accepted sale |
| [Order publication][test-create-order]   | 1       | 1            | No dependency on this matrix                                   |

Run `python -m pytest --collect-only -q` from Orders. Expect 15 nodes before the edit and 18
after. Inspect all three new node IDs with `-k empty-stock` and verify that `-m idempotency`
still selects two. If the new guarantee concerns only product setup, test that fixture
separately instead of adding three integration cases.

## Prove the new check earns its place

1. Start the [Orders lab][orders-guide] and run
   `python -m pytest -q -k "empty-stock or unknown-sku"`. Check the actual reason and product
   response in both branches.
2. In a local copy replace the setup guard with a truthiness check. A focused fixture test
   recording `create_product` should now see zero calls where one was required.
3. At the service boundary the missing product should lead to the wrong reason or a failed
   lookup. A schema error before publication would test a different fault.
4. Restore the guard. Compare the selected nodes, failures and cleanup with the baseline.

A replay sends a second message. Give it a separate scenario so every ordinary reservation
still sends exactly one. Split a row out when it changes who owns setup or what proves completion.

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[fixtures-products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
[warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/schema/warehouse.py
[base]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/schema/base.py
[test-reservation]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation.py
[test-stock-decision]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_stock_decision.py
[test-order-fulfillment]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/orders/test_order_fulfillment.py
[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[test-create-order]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/orders/test_create_order.py
[orders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/README.md
