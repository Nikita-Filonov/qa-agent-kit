from playwright.sync_api import Page

from elements.controls import Button, Input


class TaskFormComponent:
    def __init__(self, page: Page) -> None:
        self.title_input = Input(page, "new-title")
        self.create_button = Button(page, "create")

    def check_visible(self) -> None:
        self.title_input.check_visible()
        self.create_button.check_visible()

    def create_task(self, title: str) -> None:
        self.title_input.fill(title)
        self.create_button.click()
