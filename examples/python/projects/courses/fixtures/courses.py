from collections.abc import Iterator
from uuid import UUID

import pytest
from contracts.services.courses.course_pb2 import Course

from assertions.courses import assert_created_course
from builders.courses import build_course_request
from clients.base import build_grpc_channel
from clients.courses.client import CoursesGRPCClient
from config import settings


@pytest.fixture(scope="session")
def courses_client() -> Iterator[CoursesGRPCClient]:
    with build_grpc_channel() as channel:
        yield CoursesGRPCClient(channel, settings.timeout)


@pytest.fixture
def course(courses_client: CoursesGRPCClient) -> Iterator[Course]:
    request = build_course_request()
    response = courses_client.create_course_api(request)
    assert response.HasField("course"), "CreateCourse returned no course"
    course_id = UUID(response.course.id)
    try:
        assert_created_course(response.course, request)
        yield response.course
    finally:
        courses_client.delete_course(course_id)
