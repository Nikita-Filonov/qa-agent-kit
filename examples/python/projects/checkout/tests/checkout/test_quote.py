from operator import attrgetter

import allure
import pytest

from assertions.checkout import assert_invalid_quantity, assert_price_lookup, assert_quote
from assertions.http import assert_http_error
from clients.checkout.client import CheckoutClient
from clients.checkout.schema import QuoteRequest
from mocks.pricing import PricingStub
from testdata.pricing import PRICING_ERRORS, PricingErrorCase


@pytest.mark.regression
@pytest.mark.checkout
@pytest.mark.isolation
@allure.feature("Checkout")
@allure.story("Cart quotes")
class TestQuote:
    @allure.title("The cart total uses the price returned for the requested SKU")
    async def test_total(self, checkout_client: CheckoutClient, pricing: PricingStub) -> None:
        request = QuoteRequest(sku="TEA-42", quantity=3)
        pricing.return_price(cents=125)

        response = await checkout_client.quote_api(request)

        assert_quote(response, request, total_cents=375)
        assert_price_lookup(pricing, request.sku)

    @pytest.mark.parametrize("case", PRICING_ERRORS, ids=attrgetter("failure.value"))
    @allure.title("Pricing failure maps to a public error [{param_id}]")
    async def test_pricing_error(
        self,
        checkout_client: CheckoutClient,
        pricing: PricingStub,
        case: PricingErrorCase,
    ) -> None:
        request = QuoteRequest(sku="TEA-42", quantity=1)
        pricing.fail_with(case.failure)

        response = await checkout_client.quote_api(request)

        assert_http_error(response, case.status, case.detail)
        assert_price_lookup(pricing, request.sku)

    @pytest.mark.parametrize("quantity", [0, -1], ids=["zero", "negative"])
    @allure.title("Invalid quantity is rejected before any price lookup [{param_id}]")
    async def test_invalid_quantity(
        self, checkout_client: CheckoutClient, pricing: PricingStub, quantity: int
    ) -> None:
        request = QuoteRequest(sku="TEA-42", quantity=quantity)

        response = await checkout_client.quote_api(request)

        assert_invalid_quantity(response, pricing)
