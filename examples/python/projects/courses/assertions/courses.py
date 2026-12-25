import allure
from contracts.services.courses.course_pb2 import Course
from contracts.services.courses.rpc_create_course_pb2 import CreateCourseRequest
from contracts.services.courses.rpc_get_course_pb2 import GetCourseResponse

from assertions.base import assert_equal


@allure.step("Check course creation against the request")
def assert_created_course(actual: Course, expected: CreateCourseRequest) -> None:
    assert actual.created_at, "Missing creation time"
    _assert_course_fields(actual, expected)


def _assert_course_fields(actual: Course, expected: Course | CreateCourseRequest) -> None:
    assert_equal(actual.title, expected.title, "title")
    assert_equal(actual.description, expected.description, "description")
    assert_equal(actual.author, expected.author, "author")
    assert_equal(actual.category, expected.category, "category")
    assert_equal(actual.level, expected.level, "level")
    assert_equal(actual.price, expected.price, "price")


@allure.step("Check persisted course against the original snapshot")
def assert_get_course_response(response: GetCourseResponse, expected: Course) -> None:
    assert response.HasField("course"), "GetCourse returned no course"
    assert_equal(response.course.id, expected.id, "course ID")
    assert_equal(response.course.created_at, expected.created_at, "creation time")
    _assert_course_fields(response.course, expected)
