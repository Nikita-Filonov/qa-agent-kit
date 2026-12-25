from dataclasses import dataclass
from http import HTTPStatus
from operator import attrgetter

import httpx
import pytest

from mocks.checkout import quote


@dataclass(frozen=True)
class QuoteCase:
    name: str
    unit_cents: int
    quantity: int
    total_cents: int


QUOTES = (
    QuoteCase("single", unit_cents=125, quantity=1, total_cents=125),
    QuoteCase("three-items", unit_cents=125, quantity=3, total_cents=375),
    QuoteCase("free-product", unit_cents=0, quantity=2, total_cents=0),
)


@pytest.mark.parametrize("case", QUOTES, ids=attrgetter("name"))
def test_cart_total(case: QuoteCase) -> None:
    def pricing(request: httpx.Request) -> httpx.Response:
        return httpx.Response(HTTPStatus.OK, json={"unit_cents": case.unit_cents})

    with httpx.Client(
        base_url="https://pricing.example", transport=httpx.MockTransport(pricing)
    ) as client:
        total = quote(client, "TEA", quantity=case.quantity)

    assert total == case.total_cents
