import pytest
from playwright.sync_api import Page

from mocks.tasks import TasksAPI
from tools.frontend import serve_frontend
from tools.routes import ORIGIN, APIRoute


@pytest.fixture
def tasks_api(page: Page) -> TasksAPI:
    serve_frontend(page)
    api = TasksAPI()
    page.route(f"{ORIGIN}{APIRoute.TASKS}**", api.handle)
    return api
