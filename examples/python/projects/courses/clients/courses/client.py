from uuid import UUID

import allure
import grpc
from contracts.services.courses.courses_service_pb2_grpc import CoursesServiceStub
from contracts.services.courses.rpc_create_course_pb2 import (
    CreateCourseRequest,
    CreateCourseResponse,
)
from contracts.services.courses.rpc_delete_course_pb2 import (
    DeleteCourseRequest,
    DeleteCourseResponse,
)
from contracts.services.courses.rpc_get_course_pb2 import GetCourseRequest, GetCourseResponse


class CoursesGRPCClient:
    def __init__(self, channel: grpc.Channel, timeout: float) -> None:
        self._stub = CoursesServiceStub(channel)
        self._timeout = timeout

    @allure.step("Create course")
    def create_course_api(self, request: CreateCourseRequest) -> CreateCourseResponse:
        return self._stub.CreateCourse(request, timeout=self._timeout)

    @allure.step("Read course")
    def get_course_api(self, request: GetCourseRequest) -> GetCourseResponse:
        return self._stub.GetCourse(request, timeout=self._timeout)

    @allure.step("Delete course")
    def delete_course_api(self, request: DeleteCourseRequest) -> DeleteCourseResponse:
        return self._stub.DeleteCourse(request, timeout=self._timeout)

    def get_course(self, course_id: UUID) -> GetCourseResponse:
        return self.get_course_api(GetCourseRequest(id=str(course_id)))

    def delete_course(self, course_id: UUID) -> DeleteCourseResponse:
        return self.delete_course_api(DeleteCourseRequest(id=str(course_id)))
