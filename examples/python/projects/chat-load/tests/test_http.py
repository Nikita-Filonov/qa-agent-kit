from http import HTTPStatus
from unittest import TestCase
from unittest.mock import Mock

from locust.clients import ResponseContextManager
from requests.exceptions import ReadTimeout

from checks.http import check_status


class TestStatus(TestCase):
    def test_timeout_keeps_the_failure_category_without_the_request_url(self) -> None:
        response = Mock(spec=ResponseContextManager, status_code=0, error=ReadTimeout("/users/42"))

        self.assertFalse(check_status(response, HTTPStatus.OK))

        response.failure.assert_called_once_with("Transport error: ReadTimeout")

    def test_completed_request_reports_the_actual_status(self) -> None:
        response = Mock(spec=ResponseContextManager, status_code=503, error=None)

        self.assertFalse(check_status(response, HTTPStatus.OK))

        response.failure.assert_called_once_with("Expected 200, received 503")
