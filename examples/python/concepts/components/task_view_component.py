from playwright.sync_api import Page

from elements.controls import Button, Text


class TaskViewComponent:
    def __init__(self, page: Page) -> None:
        self.title = Text(page, "task-{task_id}-title")
        self.delete_button = Button(page, "task-{task_id}-delete")

    def check_visible(self, task_id: int, title: str) -> None:
        self.title.check_visible(task_id=task_id)
        self.title.check_text(title, task_id=task_id)
        self.delete_button.check_visible(task_id=task_id)

    def delete(self, task_id: int) -> None:
        self.delete_button.click(task_id=task_id)

    def check_removed(self, task_id: int) -> None:
        self.title.check_removed(task_id=task_id)
        self.delete_button.check_removed(task_id=task_id)
