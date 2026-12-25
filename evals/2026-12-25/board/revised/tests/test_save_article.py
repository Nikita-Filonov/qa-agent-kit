import json
from dataclasses import asdict, replace
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Page, Request, Route

from .reading_queue import QUEUE_URL, Article, ReadingQueue

pytestmark = pytest.mark.browser_context_args(service_workers="block")

INDEX = Path(__file__).resolve().parents[1] / "index.html"
ARTICLES_URL = f"{QUEUE_URL}api/articles"
FIRST = Article(id=81, title="A field guide to clouds")
SECOND = Article(id=17, title=FIRST.title)


class ReadingSite:
    def __init__(self) -> None:
        self.requests: list[Request] = []
        self.patch_status = 204

    def handle(self, route: Route) -> None:
        request = route.request
        self.requests.append(request)
        if request.method == "GET" and request.url == QUEUE_URL:
            route.fulfill(path=INDEX)
        elif request.method == "GET" and request.url == ARTICLES_URL:
            route.fulfill(json=[asdict(FIRST), asdict(SECOND)])
        elif request.method == "PATCH" and request.url.startswith(f"{ARTICLES_URL}/"):
            route.fulfill(status=self.patch_status)
        else:
            route.abort()

    @allure.step("Check one initial load and {attempts} saves of article {article_id}")
    def check_requests(self, article_id: int, *, attempts: int) -> None:
        initial_load = [("GET", QUEUE_URL), ("GET", ARTICLES_URL)]
        saves = [("PATCH", f"{ARTICLES_URL}/{article_id}")] * attempts
        assert [(req.method, req.url) for req in self.requests] == initial_load + saves
        for request in self.requests[2:]:
            payload = json.loads(request.post_data or "null")
            assert payload == {"saved": True}
            assert payload["saved"] is True  # JSON 1 compares equal to True in Python.


@pytest.fixture
def site(page: Page) -> ReadingSite:
    site = ReadingSite()
    page.context.route("**/*", site.handle)
    return site


@pytest.fixture
def queue(page: Page, site: ReadingSite) -> ReadingQueue:
    queue = ReadingQueue(page)
    with page.expect_response(ARTICLES_URL, timeout=5000):
        queue.open()
    site.check_requests(SECOND.id, attempts=0)
    queue.check_articles(FIRST, SECOND)
    return queue


def test_save_changes_only_the_second_article(queue: ReadingQueue, site: ReadingSite) -> None:
    queue.save(SECOND.id)

    queue.check_notice("Saved")
    queue.check_articles(FIRST, replace(SECOND, saved=True))
    site.check_requests(SECOND.id, attempts=1)


def test_failed_save_keeps_article_unsaved_until_retry(
    queue: ReadingQueue, site: ReadingSite
) -> None:
    site.patch_status = 503
    queue.save(SECOND.id)

    queue.check_notice("Try again")
    queue.check_articles(FIRST, SECOND)
    site.check_requests(SECOND.id, attempts=1)

    site.patch_status = 204
    queue.save(SECOND.id)

    queue.check_notice("Saved")
    queue.check_articles(FIRST, replace(SECOND, saved=True))
    site.check_requests(SECOND.id, attempts=2)
