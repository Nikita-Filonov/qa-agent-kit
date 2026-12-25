from http import HTTPStatus

import allure
from httpx import Response

from assertions.base import assert_equal
from assertions.http import assert_http_error, assert_status_code
from clients.http.users.schema import CreateUserRequest, User


@allure.step("Check registered profile")
def assert_user_created(response: Response, expected: CreateUserRequest) -> User:
    assert_status_code(response, HTTPStatus.CREATED)
    user = User.model_validate_json(response.content)
    assert_equal(user.id, expected.id, "user ID")
    assert_equal(user.username, expected.username, "username")
    return user


@allure.step("Check the stored profile")
def assert_user_response(response: Response, expected: User) -> None:
    assert_status_code(response, HTTPStatus.OK)
    assert_equal(User.model_validate_json(response.content), expected, "profile")


@allure.step("Check registration conflict")
def assert_duplicate_user(response: Response, original: User) -> None:
    assert_http_error(response, HTTPStatus.CONFLICT, f'User with id "{original.id}" already exists')
