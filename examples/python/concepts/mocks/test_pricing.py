from http import HTTPStatus
from unittest.mock import Mock

import httpx
import pytest

from mocks.checkout import quote


def test_valid_cart_makes_one_price_lookup() -> None:
    pricing = Mock(return_value=httpx.Response(HTTPStatus.OK, json={"unit_cents": 125}))
    with httpx.Client(
        base_url="https://pricing.example", transport=httpx.MockTransport(pricing)
    ) as http:
        total = quote(http, "TEA", quantity=3)

    assert total == 375
    pricing.assert_called_once()
    request = pricing.call_args.args[0]
    assert request.method == "GET"
    assert request.url == "https://pricing.example/prices/TEA"


def test_invalid_cart_never_reaches_pricing() -> None:
    pricing = Mock(side_effect=AssertionError("Unexpected price lookup"))
    with httpx.Client(
        base_url="https://pricing.example", transport=httpx.MockTransport(pricing)
    ) as http:
        with pytest.raises(ValueError, match="Invalid quantity"):
            quote(http, "TEA", quantity=0)

    pricing.assert_not_called()
