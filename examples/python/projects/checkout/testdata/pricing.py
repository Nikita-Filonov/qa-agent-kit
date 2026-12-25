from dataclasses import dataclass
from http import HTTPStatus

from mocks.pricing import PricingFailure


@dataclass(frozen=True)
class PricingErrorCase:
    failure: PricingFailure
    status: HTTPStatus
    detail: str


PRICING_ERRORS = (
    PricingErrorCase(PricingFailure.UNKNOWN_SKU, status=HTTPStatus.NOT_FOUND, detail="Unknown SKU"),
    PricingErrorCase(
        PricingFailure.UNAVAILABLE, status=HTTPStatus.BAD_GATEWAY, detail="Pricing unavailable"
    ),
    PricingErrorCase(
        PricingFailure.MALFORMED_PRICE, status=HTTPStatus.BAD_GATEWAY, detail="Pricing unavailable"
    ),
    PricingErrorCase(
        PricingFailure.TIMEOUT, status=HTTPStatus.BAD_GATEWAY, detail="Pricing unavailable"
    ),
)
