import pytest
from playwright.sync_api import Page, Route

from pages.tasks_page import TasksPage


@pytest.fixture
def browser_context_args(browser_context_args: dict) -> dict:
    return {**browser_context_args, "base_url": "https://tasks.example"}


def _serve_board(route: Route) -> None:
    if route.request.url != "https://tasks.example/boards/7/tasks":
        route.abort()
        return
    route.fulfill(
        content_type="text/html",
        body="""
        <h1 data-testid="page-title">Shipping</h1>
        <input data-testid="new-title"><button data-testid="create">Create</button>
        <span data-testid="task-9-title">Pack</span><button data-testid="task-9-delete">Delete</button>
    """,
    )


def test_open_the_requested_board(page: Page) -> None:
    page.route("**/*", _serve_board)
    tasks = TasksPage(page)

    tasks.open(board_id=7)

    tasks.check_visible("Shipping")
    tasks.task.check_visible(task_id=9, title="Pack")
