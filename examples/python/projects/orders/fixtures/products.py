from operator import attrgetter
from uuid import uuid4

import pytest

from clients.http.warehouse import WarehouseHTTPClient
from expectations.warehouse import verify_product_created
from schema.warehouse import ProductSchema
from testdata.products import STOCK_CASES, StockCase


@pytest.fixture
def sku() -> str:
    return f"TEA-{uuid4().hex.upper()}"


@pytest.fixture(params=STOCK_CASES, ids=attrgetter("name"))
def stock_case(request: pytest.FixtureRequest) -> StockCase:
    return request.param


@pytest.fixture
def prepare_stock(sku: str, stock_case: StockCase, warehouse_client: WarehouseHTTPClient) -> None:
    if stock_case.initial is not None:
        product = ProductSchema(sku=sku, available=stock_case.initial)
        response = warehouse_client.create_product(product)
        verify_product_created(response, product)
