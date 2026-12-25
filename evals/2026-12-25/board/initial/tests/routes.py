from dataclasses import asdict
from http import HTTPStatus
from pathlib import Path

from playwright.sync_api import Request, Route

from .reading_queue import HOME, Article

INDEX = Path(__file__).resolve().parents[1] / "index.html"
ARTICLES_URL = f"{HOME}api/articles"


class ReadingRoutes:
    def __init__(self, articles: tuple[Article, ...], *responses: HTTPStatus) -> None:
        self.articles = articles
        self.responses = iter(responses)
        self.writes: list[Request] = []
        self.page_loads = 0

    def handle(self, route: Route) -> None:
        request = route.request
        if request.method == "GET" and request.url == HOME:
            self.page_loads += 1
            route.fulfill(path=INDEX)
        elif request.method == "GET" and request.url == ARTICLES_URL:
            route.fulfill(json=[asdict(article) for article in self.articles])
        elif request.method == "PATCH" and request.url.startswith(f"{ARTICLES_URL}/"):
            self.writes.append(request)
            route.fulfill(status=next(self.responses, HTTPStatus.BAD_REQUEST))
        else:
            if request.method != "GET":
                self.writes.append(request)
            route.abort()
