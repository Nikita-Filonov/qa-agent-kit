import allure
import pytest

from assertions.users import assert_duplicate_user, assert_user_created, assert_user_response
from clients.http.users.client import UsersHTTPClient
from clients.http.users.schema import CreateUserRequest, User


@pytest.mark.regression
@pytest.mark.http
@pytest.mark.users
@allure.feature("Users")
@allure.story("Registration")
class TestRegistration:
    @allure.title("Registered users can read their profile")
    async def test_registration(self, users_client: UsersHTTPClient) -> None:
        request = CreateUserRequest(username="Ada")
        response = await users_client.create_user_api(request)
        created = assert_user_created(response, request)

        stored = await users_client.get_user_api(request.id)
        assert_user_response(stored, created)

    @allure.title("A duplicate ID cannot overwrite the existing user")
    async def test_duplicate_id(self, users_client: UsersHTTPClient, sender: User) -> None:
        duplicate = CreateUserRequest(id=sender.id, username="Grace")

        response = await users_client.create_user_api(duplicate)
        assert_duplicate_user(response, sender)

        stored = await users_client.get_user_api(sender.id)
        assert_user_response(stored, sender)
