import allure
from playwright.sync_api import Locator, Page, expect

from tools.logger import get_logger

logger = get_logger(__name__)


class BaseElement:
    def __init__(self, page: Page, locator: str, name: str) -> None:
        self.page = page
        self.locator = locator
        self.name = name

    def get_locator(self, nth: int | None = None, **params: int) -> Locator:
        selector = self.locator.format(**params)
        logger.info("Locate %s by %s, index=%s", self.name, selector, nth)
        locator = self.page.locator(selector)
        return locator if nth is None else locator.nth(nth)

    def check_visible(self, **params: int) -> None:
        with allure.step(f"Check that {self.name} is visible"):
            expect(self.get_locator(**params)).to_be_visible()

    def check_count(self, count: int, **params: int) -> None:
        with allure.step(f"Check {self.name} count equals {count}"):
            expect(self.get_locator(**params)).to_have_count(count)

    def check_attribute(self, attribute: str, value: str, **params: int) -> None:
        with allure.step(f"Check {attribute} of {self.name} equals {value}"):
            expect(self.get_locator(**params)).to_have_attribute(attribute, value)
