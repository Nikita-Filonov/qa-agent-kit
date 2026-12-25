from playwright.sync_api import Page

from components.task_form_component import TaskFormComponent
from components.task_view_component import TaskViewComponent
from elements.controls import Text


class TasksPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.title = Text(page, "page-title")
        self.task_form = TaskFormComponent(page)
        self.task = TaskViewComponent(page)

    def open(self, board_id: int) -> None:
        self.page.goto(f"/boards/{board_id}/tasks")

    def check_visible(self, board_name: str) -> None:
        self.title.check_text(board_name)
        self.title.check_visible()
        self.task_form.check_visible()
