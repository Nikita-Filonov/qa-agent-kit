from typing import Any

import allure

from tools.logger import get_logger

logger = get_logger(__name__)


def assert_equal(actual: Any, expected: Any, name: str) -> None:
    with allure.step(f"Check that {name} equals {expected}"):
        logger.info("Check %s: expected %r, got %r", name, expected, actual)
        assert actual == expected, f"Incorrect {name}. Expected {expected!r}, got {actual!r}"
