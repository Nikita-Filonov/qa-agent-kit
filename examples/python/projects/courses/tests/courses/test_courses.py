from uuid import UUID, uuid4

import allure
import grpc
import pytest
from contracts.services.courses.course_pb2 import Course, CourseLevel

from assertions.courses import assert_get_course_response
from assertions.grpc import assert_grpc_error
from builders.courses import build_course_request
from clients.courses.client import CoursesGRPCClient


@pytest.mark.regression
@pytest.mark.grpc
@pytest.mark.courses
@allure.feature("Courses")
@allure.story("Course catalog")
class TestCourses:
    @allure.title("Reading a course preserves all fields assigned on creation")
    def test_get_course(self, courses_client: CoursesGRPCClient, course: Course) -> None:
        response = courses_client.get_course(UUID(course.id))

        assert_get_course_response(response, course)

    @allure.title("A missing course returns NOT_FOUND and the requested ID")
    def test_missing_course(self, courses_client: CoursesGRPCClient) -> None:
        missing = uuid4()

        with pytest.raises(grpc.RpcError) as error:
            courses_client.get_course(missing)

        assert_grpc_error(
            error.value, grpc.StatusCode.NOT_FOUND, f"Course with id {missing} not found"
        )

    @allure.title("An unspecified level cannot create a course")
    def test_unspecified_level(self, courses_client: CoursesGRPCClient) -> None:
        request = build_course_request(level=CourseLevel.COURSE_LEVEL_UNSPECIFIED)

        with pytest.raises(grpc.RpcError) as error:
            courses_client.create_course_api(request)

        assert_grpc_error(
            error.value, grpc.StatusCode.INVALID_ARGUMENT, "course level must be specified"
        )
