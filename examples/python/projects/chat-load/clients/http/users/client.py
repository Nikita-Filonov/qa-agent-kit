from uuid import UUID

from locust.clients import ResponseContextManager

from clients.http.base import HTTPClient
from clients.http.users.schema import CreateUserRequest


class UsersClient(HTTPClient):
    def create_user_api(self, request: CreateUserRequest) -> ResponseContextManager:
        return self.request(
            "POST", "/api/users", route="/api/users", body=request.model_dump(mode="json")
        )

    def get_user_api(self, user_id: UUID) -> ResponseContextManager:
        return self.request("GET", f"/api/users/{user_id}", route="/api/users/{id}")
