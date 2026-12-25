import allure
import pytest

from assertions.tasks import assert_created_once, assert_deleted_once
from mocks.tasks import TasksAPI
from pages.tasks_page import CheckVisibleParams, TasksPage
from schema.tasks import Task
from testdata.tasks import DeleteTaskData
from tools.routes import AppRoute


@pytest.mark.regression
@pytest.mark.tasks
@pytest.mark.ui
@allure.feature("Tasks")
@allure.story("Task list")
class TestTasks:
    @allure.title("Deleting one task preserves its neighbor")
    def test_delete_task(
        self, tasks_page: TasksPage, tasks_api: TasksAPI, delete_task_data: DeleteTaskData
    ) -> None:
        tasks = [delete_task_data.target, delete_task_data.remaining]
        tasks_api.seed(tasks)
        tasks_page.visit(AppRoute.TASKS)
        tasks_page.check_visible(CheckVisibleParams(tasks=tasks))

        tasks_page.task_list.task.delete(delete_task_data.target.id)

        tasks_page.task_list.task.check_removed(delete_task_data.target.id)
        tasks_page.task_list.check_visible([delete_task_data.remaining])
        assert_deleted_once(tasks_api, delete_task_data.target.id)

    @allure.title("Creating a task preserves the existing list")
    def test_create_task(self, tasks_page: TasksPage, tasks_api: TasksAPI) -> None:
        tasks = [Task(id=21, title="Pack order"), Task(id=8, title="Weigh parcel")]
        title = "Print label"
        tasks_api.seed(tasks)
        tasks_page.visit(AppRoute.TASKS)
        tasks_page.check_visible(CheckVisibleParams(tasks=tasks))

        tasks_page.task_form.create_task(title)

        tasks_page.task_form.check_visible()
        created = assert_created_once(tasks_api, title)
        tasks_page.task_list.check_visible([*tasks, created])
