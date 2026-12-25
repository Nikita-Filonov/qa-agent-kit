from http import HTTPStatus

from locust.clients import ResponseContextManager


def check_status(response: ResponseContextManager, expected: HTTPStatus) -> bool:
    if response.error is not None:
        response.failure(f"Transport error: {type(response.error).__name__}")
        return False

    if response.status_code == expected:
        return True
    response.failure(f"Expected {expected.value}, received {response.status_code}")
    return False
