from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient, MockTransport

from app import create_app
from clients.checkout.client import CheckoutClient
from mocks.pricing import PricingStub


@pytest.fixture
def pricing() -> PricingStub:
    return PricingStub()


@pytest.fixture
async def checkout_client(pricing: PricingStub) -> AsyncIterator[CheckoutClient]:
    async with AsyncClient(
        base_url=pricing.url, transport=MockTransport(pricing.handle)
    ) as upstream:
        app = create_app(upstream)
        async with AsyncClient(
            base_url="https://checkout.example", transport=ASGITransport(app=app)
        ) as http:
            yield CheckoutClient(http)
