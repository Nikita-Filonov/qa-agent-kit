# Preserve the generated gRPC contract

Locate the generated stub, request and response used by the running service version. Check
whether the RPC returns one response or a stream. A client that extracts only an ID removes
information needed to test presence, server defaults and metadata.

[python/projects/courses/clients/courses/client.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/clients/courses/client.py#L26-L28)

```python
    @allure.step("Read course")
    def get_course_api(self, request: GetCourseRequest) -> GetCourseResponse:
        return self._stub.GetCourse(request, timeout=self._timeout)
```

The [Courses fixture][courses] owns
the channel lifetime. The client supplies a deadline for each unary call. The typed
convenience method builds a request from a UUID. Use the direct request method for invalid
wire values that cannot be expressed through that convenience signature.

## Three different failures

1. A transport or service failure raises an RPC error. Capture it around the intended
   invocation alone. Compare status and stable detail, including the requested ID where the
   service promises it.
2. A completed RPC can carry an unhealthy or rejected application result. The
   [health example][grpc-guide] distinguishes
   `NOT_SERVING` from a failed call.
3. A completed RPC can omit a required submessage. Check presence before comparing its values.
   Only use `HasField` where the generated type supports presence. See
   [protobuf presence](https://protobuf.dev/programming-guides/field_presence/).

For a server stream, distinguish a failure before the first item from a failure after a
valid prefix. A stub may return an iterator before the server rejects the request. Put the
read that should fail inside the exception check. For a successful finite stream, consume
through normal exhaustion and verify the promised items. Bound the whole exchange and cancel
a stream abandoned by the caller.

## Decide which parts of a snapshot are trustworthy

In the
[course tests][test-courses] the
read case receives a course from a fixture. The fixture has already compared fields supplied
during creation with the original request. Without that first comparison, the server could
replace the requested price at creation and return the same incorrect price on every read.

[python/projects/courses/assertions/courses.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/assertions/courses.py#L24-L29)

```python
@allure.step("Check persisted course against the original snapshot")
def assert_get_course_response(response: GetCourseResponse, expected: Course) -> None:
    assert response.HasField("course"), "GetCourse returned no course"
    assert_equal(response.course.id, expected.id, "course ID")
    assert_equal(response.course.created_at, expected.created_at, "creation time")
    _assert_course_fields(response.course, expected)
```

An ID assigned during creation can serve as a reference for retrieval. The read must preserve
it. The same applies to a server-assigned creation time. The update timestamp of an editable
resource would need its own rule. Decide this per field before comparing entire generated
messages.

## Make a refusal diagnostic

[python/projects/courses/tests/courses/test_courses.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/tests/courses/test_courses.py#L14-L35)

```python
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
```

An absent course and an unspecified course level exercise different RPCs. A broad exception
check could also pass on a connection failure or a missing method. The missing-ID case
compares the specific status and the requested ID in the detail. When an API exposes a
structured error instead, prefer its stable fields. Scope exception capture to the call so
setup cannot satisfy the assertion.

## Verify the public path

Run [Courses][courses-guide] with the documented
generated import root. Try a valid but unknown ID and a disallowed enum separately. A missing
generated import or a local UUID parsing error proves neither rejection. See
[gRPC deadlines](https://grpc.io/docs/guides/deadlines/).

[courses]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/fixtures/courses.py
[grpc-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/grpc/README.md
[test-courses]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/tests/courses/test_courses.py
[courses-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/README.md
