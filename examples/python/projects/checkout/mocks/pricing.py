from enum import StrEnum
from http import HTTPStatus

import allure
from httpx import ReadTimeout, Request, Response


class PricingFailure(StrEnum):
    UNKNOWN_SKU = "unknown-sku"
    UNAVAILABLE = "offline"
    MALFORMED_PRICE = "broken-contract"
    TIMEOUT = "timeout"


class PricingStub:
    url = "https://pricing.example"

    def __init__(self) -> None:
        self.lookups: list[Request] = []
        self._reply: Response | PricingFailure | None = None

    @allure.step("Set the unit price to {cents} cents")
    def return_price(self, cents: int) -> None:
        self._reply = Response(HTTPStatus.OK, json={"unit_cents": cents})

    @allure.step("Simulate a pricing failure")
    def fail_with(self, failure: PricingFailure) -> None:
        self._reply = failure

    def handle(self, request: Request) -> Response:
        self.lookups.append(request)
        match self._reply:
            case Response() as response:
                return response
            case PricingFailure.UNKNOWN_SKU:
                return Response(HTTPStatus.NOT_FOUND)
            case PricingFailure.UNAVAILABLE:
                return Response(HTTPStatus.SERVICE_UNAVAILABLE)
            case PricingFailure.MALFORMED_PRICE:
                return Response(HTTPStatus.OK, json={"unit_cents": "125"})
            case PricingFailure.TIMEOUT:
                raise ReadTimeout("Price lookup timed out", request=request)
            case _:
                raise AssertionError(f"Unexpected pricing request: {request.url}")
