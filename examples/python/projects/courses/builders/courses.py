from __future__ import annotations

from uuid import uuid4

from contracts.services.courses.course_pb2 import CourseLevel
from contracts.services.courses.rpc_create_course_pb2 import CreateCourseRequest


def build_course_request(
    *, level: CourseLevel.ValueType = CourseLevel.COURSE_LEVEL_ADVANCED
) -> CreateCourseRequest:
    return CreateCourseRequest(
        title=f"Async Python {uuid4()}",
        author="Ada",
        category="Engineering",
        description="Writing concurrent clients",
        price=49.50,
        level=level,
    )
