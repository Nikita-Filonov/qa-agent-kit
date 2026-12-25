# Name the facts that select a scenario

A fixture can supply a unique SKU. The case must still explain why quantity three should leave
seven units. Keep independent inputs and expected results together when several tests exercise
the same decision.

[python/projects/orders/testdata/products.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py#L6-L15)

```python
@dataclass(frozen=True)
class StockCase:
    name: str
    initial: int | None
    quantity: int
    remaining: int | None
    reason: RejectionReason | None = None


RESERVED = StockCase("reserved", initial=10, quantity=3, remaining=7)
```

In [the four stock cases][products],
`last-item` starts at one and ends at zero. The
[stock check][warehouse] expects a
200 with `available=0`. For `unknown-sku` it expects a specific 404. Replacing
`if remaining is None` with `if not remaining` confuses those outcomes.

The [setup branch][fixtures-products] has a
different blind spot. No existing case starts with zero. Changing
`if stock_case.initial is not None` to a truthiness check would currently leave this matrix
green. [Design an empty-stock case][add-scenario] to expose that fault.

## Choose a model by the information it preserves

A frozen dataclass suits named domain inputs. Pydantic suits a boundary that must validate
data. A frozen object containing a mutable collection still allows mutation inside the
collection. Create fresh members if a caller will modify them.

A positional pair like `tuple[Task, Task]` leaves a deletion test guessing which item should
remain. [DeleteTaskData][tasks]
preserves both roles. For a single title used once, a descriptive local string is enough.

Run the [quote cases][test-data-guide]. Change the input
quantity alone. The independent expected amount should expose the discrepancy. Use
[parametrization][parametrization] to preserve readable identities in reports.

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[warehouse]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/expectations/warehouse.py
[fixtures-products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/products.py
[add-scenario]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/add-scenario.md
[tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/testdata/tasks.py
[test-data-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/test_data/README.md
[parametrization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/pytest/parametrization.md
