from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from config import settings
from tools.diagnostics import capture_failure
from tools.routes import ORIGIN


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    return {**browser_context_args, "base_url": ORIGIN, "service_workers": "block"}


@pytest.fixture
def page(page: Page, request: pytest.FixtureRequest, output_path: str) -> Iterator[Page]:
    page.set_default_timeout(settings.timeout_ms)
    expect.set_options(timeout=settings.timeout_ms)
    yield page

    report = getattr(request.node, "rep_call", None)
    if report and report.failed and not page.is_closed():
        capture_failure(page, Path(output_path))
