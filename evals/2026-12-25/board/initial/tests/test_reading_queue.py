from dataclasses import replace
from http import HTTPStatus

import allure
import pytest
from playwright.sync_api import Page

from .reading_queue import Article, ReadingQueue
from .routes import ARTICLES_URL, ReadingRoutes

pytestmark = pytest.mark.browser_context_args(service_workers="block")

FIRST = Article(id=47, title="A field guide to tides")
SECOND = Article(id=13, title=FIRST.title)


def open_queue(page: Page, routes: ReadingRoutes) -> ReadingQueue:
    page.route("**/*", routes.handle)
    queue = ReadingQueue(page)
    queue.open()
    queue.check_articles(FIRST, SECOND)
    assert not routes.writes
    return queue


@allure.step("Check {attempts} save requests for article {article_id}")
def assert_save_requests(routes: ReadingRoutes, article_id: int, attempts: int) -> None:
    assert routes.page_loads == 1, "The queue reloaded during save"
    assert len(routes.writes) == attempts, routes.writes
    for request in routes.writes:
        assert request.method == "PATCH"
        assert request.url == f"{ARTICLES_URL}/{article_id}"
        media_type = request.headers["content-type"].split(";")[0]
        assert media_type.strip().lower() == "application/json"
        body = request.post_data_json
        assert body == {"saved": True}
        assert body["saved"] is True  # JSON 1 also compares equal to True.


def test_save_changes_only_the_second_article(page: Page) -> None:
    routes = ReadingRoutes((FIRST, SECOND), HTTPStatus.NO_CONTENT)
    queue = open_queue(page, routes)

    queue.save(SECOND.id)

    queue.check_status("Saved")
    queue.check_articles(FIRST, replace(SECOND, saved=True))
    assert_save_requests(routes, SECOND.id, attempts=1)


def test_failed_save_keeps_articles_unsaved_and_allows_retry(page: Page) -> None:
    routes = ReadingRoutes((FIRST, SECOND), HTTPStatus.SERVICE_UNAVAILABLE, HTTPStatus.NO_CONTENT)
    queue = open_queue(page, routes)

    queue.save(SECOND.id)

    queue.check_status("Try again")
    queue.check_articles(FIRST, SECOND)
    assert_save_requests(routes, SECOND.id, attempts=1)

    queue.save(SECOND.id)

    queue.check_status("Saved")
    queue.check_articles(FIRST, replace(SECOND, saved=True))
    assert_save_requests(routes, SECOND.id, attempts=2)
