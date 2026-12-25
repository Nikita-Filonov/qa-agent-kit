from dataclasses import dataclass

import allure
from playwright.sync_api import Page

from components.task_form import TaskFormComponent
from components.task_list import TaskListComponent
from elements.text import Text
from pages.base_page import BasePage
from schema.tasks import Task


@dataclass(frozen=True)
class CheckVisibleParams:
    tasks: list[Task]


class TasksPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = Text(page, '[data-testid="tasks-page-title"]', "page title")
        self.task_form = TaskFormComponent(page)
        self.task_list = TaskListComponent(page)

    @allure.step("Check the Todo page")
    def check_visible(self, params: CheckVisibleParams) -> None:
        self.title.check_visible()
        self.title.check_text("Todo list")
        self.task_form.check_visible()
        self.task_list.check_visible(params.tasks)
