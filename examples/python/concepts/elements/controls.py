from playwright.sync_api import expect

from elements.base_element import BaseElement


class Text(BaseElement):
    def check_text(self, expected: str, **params: int) -> None:
        expect(self.get_locator(**params)).to_have_text(expected)


class Button(BaseElement):
    def click(self, **params: int) -> None:
        self.get_locator(**params).click()


class Input(BaseElement):
    def fill(self, value: str) -> None:
        self.get_locator().fill(value)
        expect(self.get_locator()).to_have_value(value)
