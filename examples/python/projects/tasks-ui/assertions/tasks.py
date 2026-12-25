from http import HTTPMethod

import allure

from assertions.base import assert_equal
from mocks.tasks import TasksAPI, TaskWrite
from schema.tasks import Task
from tools.routes import APIRoute


@allure.step("Check a single deletion of task {task_id}")
def assert_deleted_once(api: TasksAPI, task_id: int) -> None:
    assert_equal(
        api.writes,
        [TaskWrite(method=HTTPMethod.DELETE, path=f"{APIRoute.TASKS}/{task_id}")],
        "task writes",
    )


@allure.step("Check a single task creation")
def assert_created_once(api: TasksAPI, title: str) -> Task:
    assert_equal(
        api.writes,
        [TaskWrite(method=HTTPMethod.POST, path=APIRoute.TASKS, body={"title": title})],
        "task writes",
    )
    assert api.created is not None, "Task creation did not complete"
    return api.created
