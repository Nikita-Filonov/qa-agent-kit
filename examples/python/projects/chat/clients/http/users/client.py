from uuid import UUID

from httpx import Response

from clients.http.base import BaseHTTPClient
from clients.http.users.schema import CreateUserRequest


class UsersHTTPClient(BaseHTTPClient):
    async def create_user_api(self, request: CreateUserRequest) -> Response:
        return await self.post("/api/users", request)

    async def get_user_api(self, user_id: UUID) -> Response:
        return await self.get(f"/api/users/{user_id}")
