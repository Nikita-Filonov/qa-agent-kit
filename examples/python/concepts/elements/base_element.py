from playwright.sync_api import Locator, Page, expect


class BaseElement:
    def __init__(self, page: Page, locator: str) -> None:
        self.page = page
        self.locator = locator

    def get_locator(self, nth: int | None = None, **params: int) -> Locator:
        locator = self.page.get_by_test_id(self.locator.format(**params))
        return locator if nth is None else locator.nth(nth)

    def check_visible(self, **params: int) -> None:
        expect(self.get_locator(**params)).to_be_visible()

    def check_removed(self, **params: int) -> None:
        expect(self.get_locator(**params)).to_have_count(0)
