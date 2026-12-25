from http import HTTPStatus

from locust.clients import ResponseContextManager
from pydantic import ValidationError

from checks.http import check_status
from clients.http.users.schema import CreateUserRequest, User


def _read_user(response: ResponseContextManager, status: HTTPStatus) -> User | None:
    if not check_status(response, status):
        return None
    try:
        return User.model_validate_json(response.content)
    except ValidationError:
        response.failure("Invalid user response")
        return None


def check_registration(response: ResponseContextManager, request: CreateUserRequest) -> User | None:
    user = _read_user(response, HTTPStatus.CREATED)
    if user is None:
        return None
    if user.id != request.id or user.username != request.username:
        response.failure("Created user differs from registration request")
        return None
    return user


def check_profile(response: ResponseContextManager, expected: User) -> None:
    user = _read_user(response, HTTPStatus.OK)
    if user is not None and user != expected:
        response.failure("Profile differs from registration snapshot")
