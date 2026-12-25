from uuid import uuid4

import pytest


@pytest.fixture
def sku(testrun_uid: str, worker_id: str) -> str:
    return f"TEA-{testrun_uid}-{worker_id}-{uuid4().hex}"


@pytest.mark.parametrize("quantity", [1, 2, 3, 4])
def test_each_order_gets_a_private_product(
    sku: str,
    testrun_uid: str,
    worker_id: str,
    quantity: int,
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    namespace = f"TEA-{testrun_uid}-{worker_id}-"
    assert sku.startswith(namespace)
    # Exclusive creation exposes key reuse within a worker. Files live until session cleanup.
    product = tmp_path_factory.getbasetemp() / sku
    with product.open("x") as record:
        record.write(str(quantity))
    assert product.read_text() == str(quantity)
