import pytest
from playwright.sync_api import Page

from mocks.tasks import TasksAPI
from pages.tasks_page import TasksPage


@pytest.fixture
def tasks_page(page: Page, tasks_api: TasksAPI) -> TasksPage:
    return TasksPage(page)
