from httpx import Response

from clients.http.base import BaseHTTPClient


class MessagesHTTPClient(BaseHTTPClient):
    async def get_messages_api(self) -> Response:
        return await self.get("/api/messages")
