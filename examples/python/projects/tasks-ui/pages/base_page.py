import allure
from playwright.sync_api import Page

from tools.logger import get_logger
from tools.routes import AppRoute

logger = get_logger(__name__)


class BasePage:
    def __init__(self, page: Page) -> None:
        self._page = page

    @allure.step("Open {route}")
    def visit(self, route: AppRoute) -> None:
        logger.info("Open %s", route)
        self._page.goto(route)
