import allure
from playwright.sync_api import Page

from components.base_component import BaseComponent
from elements.base_element import BaseElement
from elements.button import Button
from elements.text import Text
from schema.tasks import Task


class TaskViewComponent(BaseComponent):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        row = '#task-list > li[data-testid="tasks-page-task-item-{task_id}"]'
        self.root = BaseElement(page, row, "task row")
        self.title = Text(
            page, row + ' [data-testid="tasks-page-task-title-{task_id}"]', "task title"
        )
        self.delete_button = Button(
            page, row + ' [data-testid="tasks-page-delete-task-button-{task_id}"]', "Delete"
        )

    @allure.step("Check task {task}")
    def check_visible(self, task: Task) -> None:
        self.root.check_visible(task_id=task.id)
        self.root.check_attribute("data-id", str(task.id), task_id=task.id)
        self.title.check_visible(task_id=task.id)
        self.title.check_text(task.title, task_id=task.id)
        self.delete_button.check_visible(task_id=task.id)
        self.delete_button.check_enabled(task_id=task.id)

    @allure.step("Delete task {task_id}")
    def delete(self, task_id: int) -> None:
        self.delete_button.click(task_id=task_id)

    @allure.step("Check that task {task_id} left the DOM")
    def check_removed(self, task_id: int) -> None:
        self.root.check_count(0, task_id=task_id)
