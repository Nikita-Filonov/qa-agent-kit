import logging
from http import HTTPStatus

import allure
import httpx
import pytest

logger = logging.getLogger(__name__)


def response_summary(response: httpx.Response) -> str:
    return f"{response.request.method} {response.request.url.path} returned {response.status_code}"


def assert_accepted(response: httpx.Response) -> None:
    with allure.step("Check order submission"):
        summary = response_summary(response)
        logger.info("%s", summary)
        allure.attach(summary, name="Order response", attachment_type=allure.attachment_type.TEXT)
        assert response.status_code == HTTPStatus.ACCEPTED, summary


def test_failure_reports_the_route_without_query_or_headers(
    caplog: pytest.LogCaptureFixture,
) -> None:
    request = httpx.Request(
        "POST", "https://orders.example/orders?invite=private", headers={"Cookie": "id=private"}
    )
    response = httpx.Response(HTTPStatus.FORBIDDEN, request=request)

    with (
        caplog.at_level(logging.INFO, logger=__name__),
        pytest.raises(AssertionError, match="POST /orders returned 403"),
    ):
        assert_accepted(response)

    assert caplog.messages == ["POST /orders returned 403"]
