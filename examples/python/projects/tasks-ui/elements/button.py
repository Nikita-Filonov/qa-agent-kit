import allure
from playwright.sync_api import expect

from elements.base_element import BaseElement


class Button(BaseElement):
    def check_enabled(self, **params: int) -> None:
        with allure.step(f"Check that {self.name} is enabled"):
            expect(self.get_locator(**params)).to_be_enabled()

    def click(self, **params: int) -> None:
        with allure.step(f"Click {self.name}"):
            self.get_locator(**params).click()
