import allure
from playwright.sync_api import Page

from components.base_component import BaseComponent
from elements.button import Button
from elements.input import Input


class TaskFormComponent(BaseComponent):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title_input = Input(page, '[data-testid="tasks-page-task-input"]', "new task title")
        self.create_button = Button(page, '[data-testid="tasks-page-create-task-button"]', "Create")

    @allure.step("Create task {title}")
    def create_task(self, title: str) -> None:
        self.title_input.fill(title)
        self.create_button.click()

    @allure.step("Check the empty task form")
    def check_visible(self) -> None:
        self.title_input.check_visible()
        self.title_input.check_value("")
        self.create_button.check_visible()
        self.create_button.check_enabled()
