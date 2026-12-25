import allure
from playwright.sync_api import Page

from components.base_component import BaseComponent
from components.task_view import TaskViewComponent
from elements.base_element import BaseElement
from schema.tasks import Task


class TaskListComponent(BaseComponent):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.rows = BaseElement(page, "#task-list > li", "task rows")
        self.task = TaskViewComponent(page)

    @allure.step("Check the tasks in display order")
    def check_visible(self, tasks: list[Task]) -> None:
        self.rows.check_count(len(tasks))
        for index, task in enumerate(tasks):
            self.rows.check_attribute("data-id", str(task.id), nth=index)
            self.task.check_visible(task)
