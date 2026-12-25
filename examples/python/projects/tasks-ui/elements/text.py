import allure
from playwright.sync_api import expect

from elements.base_element import BaseElement


class Text(BaseElement):
    def check_text(self, expected: str, **params: int) -> None:
        with allure.step(f"Check text of {self.name} equals {expected!r}"):
            expect(self.get_locator(**params)).to_have_text(expected)
