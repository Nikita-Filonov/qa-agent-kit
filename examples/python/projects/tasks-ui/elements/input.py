import allure
from playwright.sync_api import expect

from elements.base_element import BaseElement


class Input(BaseElement):
    def fill(self, value: str) -> None:
        with allure.step(f"Fill {self.name}"):
            self.get_locator().fill(value)
            self.check_value(value)

    def check_value(self, expected: str) -> None:
        with allure.step(f"Check value of {self.name}"):
            expect(self.get_locator()).to_have_value(expected)
