from httpx import Response

from clients.base import BaseHTTPClient
from clients.checkout.schema import QuoteRequest


class CheckoutClient(BaseHTTPClient):
    async def quote_api(self, request: QuoteRequest) -> Response:
        return await self.post("/quotes", request)
