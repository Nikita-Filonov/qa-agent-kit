from http import HTTPStatus

import allure
from httpx import Response

from assertions.base import assert_equal
from assertions.http import assert_status_code
from clients.checkout.schema import QuoteRequest, QuoteResponse
from mocks.pricing import PricingStub


@allure.step("Verify the quoted total in cents")
def assert_quote(response: Response, expected: QuoteRequest, total_cents: int) -> None:
    assert_status_code(response, HTTPStatus.OK)
    quote = QuoteResponse.model_validate_json(response.content)
    assert_equal(quote.sku, expected.sku, "quoted SKU")
    assert_equal(quote.total_cents, total_cents, "total cents")


@allure.step("Verify one price lookup for {sku}")
def assert_price_lookup(pricing: PricingStub, sku: str) -> None:
    assert_equal(len(pricing.lookups), 1, "price requests")
    request = pricing.lookups[0]
    assert_equal(request.method, "GET", "price lookup method")
    assert_equal(str(request.url), f"{pricing.url}/prices/{sku}", "price lookup URL")


@allure.step("Check quantity validation before pricing")
def assert_invalid_quantity(response: Response, pricing: PricingStub) -> None:
    assert_status_code(response, HTTPStatus.UNPROCESSABLE_ENTITY)
    (error,) = response.json()["detail"]
    assert_equal(error["loc"], ["body", "quantity"], "invalid field")
    assert_equal(error["type"], "greater_than", "validation rule")
    assert_equal(pricing.lookups, [], "price requests")
