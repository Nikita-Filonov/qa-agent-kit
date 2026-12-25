from pathlib import Path

from playwright.sync_api import Page, Request, Route, expect

INDEX = Path(__file__).resolve().parents[1] / "index.html"
HOME = "https://reading.example/"
ARTICLES_URL = HOME + "api/articles"
TITLE = "Life on the coast"
FIRST_ID = "article-73"
SECOND_ID = "article-12"


def open_queue(page: Page, *save_statuses: int) -> list[Request]:
    requests: list[Request] = []
    responses = iter(save_statuses)

    def serve(route: Route) -> None:
        request = route.request
        requests.append(request)
        if request.method == "GET" and request.url == HOME:
            route.fulfill(path=INDEX)
        elif request.method == "GET" and request.url == ARTICLES_URL:
            route.fulfill(
                json=[
                    {"id": article_id, "title": TITLE, "saved": False}
                    for article_id in (FIRST_ID, SECOND_ID)
                ]
            )
        elif request.method == "PATCH" and request.url == f"{ARTICLES_URL}/{SECOND_ID}":
            route.fulfill(status=next(responses, 500))
        else:
            route.fulfill(status=404)

    page.route("**/*", serve)
    page.goto(HOME)
    expect_queue(page, second_saved=False)
    assert [(r.method, r.url) for r in requests] == [("GET", HOME), ("GET", ARTICLES_URL)]
    requests.clear()
    return requests


def expect_queue(page: Page, *, second_saved: bool) -> None:
    rows = page.get_by_role("list", name="Articles").get_by_role("listitem")
    expect(rows).to_have_count(2)
    for index, article_id in enumerate((FIRST_ID, SECOND_ID)):
        row = rows.nth(index)
        expect(row).to_have_attribute("data-article", article_id)
        expect(row.get_by_text(TITLE, exact=True)).to_be_visible()
        saved = article_id == SECOND_ID and second_saved
        button = row.get_by_role("button")
        expect(button).to_have_accessible_name("Unsave" if saved else "Save")
        expect(button).to_have_attribute("aria-pressed", str(saved).lower())
        expect(button).to_be_visible()
        expect(button).to_be_enabled()


def save_second(page: Page, requests: list[Request], *, succeeds: bool) -> None:
    second = page.get_by_role("list", name="Articles").get_by_role("listitem").nth(1)
    second.get_by_role("button", name="Save", exact=True).click()
    notice = page.get_by_role("status")
    expect(notice).to_have_text("Saved" if succeeds else "Try again")
    expect(notice).to_be_visible()
    expect_queue(page, second_saved=succeeds)

    assert [(r.method, r.url) for r in requests] == [("PATCH", f"{ARTICLES_URL}/{SECOND_ID}")]
    request = requests.pop()
    assert request.headers["content-type"].split(";")[0].lower() == "application/json"
    payload = request.post_data_json
    assert payload == {"saved": True}
    assert payload["saved"] is True  # JSON number 1 also compares equal to True.


def test_save_second_article_with_duplicate_title(page: Page) -> None:
    requests = open_queue(page, 204)
    save_second(page, requests, succeeds=True)


def test_retry_after_service_unavailable_on_same_page(page: Page) -> None:
    requests = open_queue(page, 503, 204)
    save_second(page, requests, succeeds=False)
    save_second(page, requests, succeeds=True)
