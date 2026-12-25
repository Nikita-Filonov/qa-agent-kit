from playwright.sync_api import Page, Route

from config import settings
from tools.routes import ORIGIN, AppRoute


def _serve_index(route: Route) -> None:
    route.fulfill(path=settings.frontend / "index.html")


def _serve_script(route: Route) -> None:
    route.fulfill(path=settings.frontend / "app.js")


def _block_external(route: Route) -> None:
    route.abort()


def serve_frontend(page: Page) -> None:
    if not all((settings.frontend / name).is_file() for name in ("app.js", "index.html")):
        raise FileNotFoundError("Check out the Todo frontend as described in tasks-ui/README.md")
    # Playwright matches the most recently registered route first.
    page.route("**/*", _block_external)
    page.route(f"{ORIGIN}{AppRoute.TASKS}", _serve_index)
    page.route(f"{ORIGIN}{AppRoute.SCRIPT}", _serve_script)
