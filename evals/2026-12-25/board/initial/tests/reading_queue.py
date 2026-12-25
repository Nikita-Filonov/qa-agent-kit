from dataclasses import dataclass

import allure
from playwright.sync_api import Locator, Page, expect

HOME = "https://reading.example/"


@dataclass(frozen=True)
class Article:
    id: int
    title: str
    saved: bool = False


class ArticleRow:
    def __init__(self, articles: Locator, article_id: int) -> None:
        self.root = articles.locator(f'li[data-article="{article_id}"]')
        self.title = self.root.locator("span")
        self.button = self.root.get_by_role("button")

    @allure.step("Check article {article}")
    def check_visible(self, article: Article) -> None:
        expect(self.root).to_be_visible()
        expect(self.title).to_be_visible()
        expect(self.title).to_have_text(article.title)
        expect(self.button).to_be_visible()
        expect(self.button).to_have_text("Unsave" if article.saved else "Save")
        expect(self.button).to_have_attribute("aria-pressed", "true" if article.saved else "false")
        expect(self.button).to_be_enabled()


class ReadingQueue:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.articles = page.get_by_role("list", name="Articles", exact=True)
        self.status = page.get_by_role("status")

    @allure.step("Open the reading queue")
    def open(self) -> None:
        self.page.goto(HOME)

    @allure.step("Check all articles in display order")
    def check_articles(self, *articles: Article) -> None:
        rows = self.articles.get_by_role("listitem", include_hidden=True)
        expect(rows).to_have_count(len(articles))
        for position, article in enumerate(articles):
            expect(rows.nth(position)).to_have_attribute("data-article", str(article.id))
            ArticleRow(self.articles, article.id).check_visible(article)

    @allure.step("Save article {article_id}")
    def save(self, article_id: int) -> None:
        ArticleRow(self.articles, article_id).button.click()

    @allure.step("Check the status message is '{message}'")
    def check_status(self, message: str) -> None:
        expect(self.status).to_be_visible()
        expect(self.status).to_have_text(message)
