from pathlib import Path

import allure
from playwright.sync_api import Error, Page

from config import settings
from tools.logger import get_logger

logger = get_logger(__name__)


def capture_failure(page: Page, directory: Path) -> None:
    try:
        image = page.screenshot(path=directory / "failure.png", timeout=settings.timeout_ms)
    except Error as error:
        logger.warning("Could not capture failure screenshot: %s", error)
        return
    allure.attach(image, name="Page on failure", attachment_type=allure.attachment_type.PNG)
