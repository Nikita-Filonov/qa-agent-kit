from dataclasses import dataclass

import allure
from playwright.sync_api import Locator, Page, expect

QUEUE_URL = "https://reading.example/"


@dataclass(frozen=True)
class Article:
    id: int
    title: str
    saved: bool = False


class ArticleRow:
    def __init__(self, article_list: Locator, article_id: int) -> None:
        self.root = article_list.locator(f'[data-article="{article_id}"]')
        self.button = self.root.get_by_role("button")

    def check_visible(self, article: Article) -> None:
        expect(self.root.get_by_text(article.title, exact=True)).to_be_visible()
        expect(self.button).to_be_visible()
        expect(self.button).to_have_text("Unsave" if article.saved else "Save")
        expect(self.button).to_have_attribute("aria-pressed", str(article.saved).lower())
        expect(self.button).to_be_enabled()


class ReadingQueue:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.articles = page.get_by_role("list", name="Articles", exact=True)
        self.status = page.get_by_role("status")

    @allure.step("Open the reading queue")
    def open(self) -> None:
        self.page.goto(QUEUE_URL)

    @allure.step("Check the articles in order: {articles}")
    def check_articles(self, *articles: Article) -> None:
        rows = self.articles.get_by_role("listitem", include_hidden=True)
        expect(rows).to_have_count(len(articles))
        for index, article in enumerate(articles):
            expect(rows.nth(index)).to_have_attribute("data-article", str(article.id))
            ArticleRow(self.articles, article.id).check_visible(article)

    @allure.step("Save article {article_id}")
    def save(self, article_id: int) -> None:
        ArticleRow(self.articles, article_id).button.click()

    @allure.step("Check the notice reads '{message}'")
    def check_notice(self, message: str) -> None:
        expect(self.status).to_be_visible()
        expect(self.status).to_have_text(message)
