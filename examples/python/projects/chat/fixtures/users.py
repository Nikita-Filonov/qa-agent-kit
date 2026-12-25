from collections.abc import AsyncIterator

import pytest
from httpx import AsyncClient

from assertions.users import assert_user_created
from clients.http.base import build_http_client
from clients.http.users.client import UsersHTTPClient
from clients.http.users.schema import CreateUserRequest, User


@pytest.fixture
async def http_client() -> AsyncIterator[AsyncClient]:
    async with build_http_client() as client:
        yield client


@pytest.fixture
def users_client(http_client: AsyncClient) -> UsersHTTPClient:
    return UsersHTTPClient(http_client)


async def _register(client: UsersHTTPClient, name: str) -> User:
    request = CreateUserRequest(username=name)
    response = await client.create_user_api(request)
    return assert_user_created(response, request)


@pytest.fixture
async def sender(users_client: UsersHTTPClient) -> User:
    return await _register(users_client, "Ada")


@pytest.fixture
async def receiver(users_client: UsersHTTPClient) -> User:
    return await _register(users_client, "Grace")
