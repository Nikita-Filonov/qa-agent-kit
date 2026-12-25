from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum, unique
from typing import Self

from qa_agent_kit.errors import KitError
from qa_agent_kit.models.languages import Language


class SkillSelection(StrEnum):
    ALL = "all"

    @classmethod
    def parse(cls, value: str) -> Language | SkillSelection:
        if value == cls.ALL:
            return cls.ALL
        return Language.parse(value)


@unique
class SkillName(StrEnum):
    QA_ANALYZE_COVERAGE = "qa-analyze-coverage"
    QA_ANALYZE_PROJECT = "qa-analyze-project"
    QA_DEBUG_TESTS = "qa-debug-tests"
    QA_DESIGN_TEST_SCENARIOS = "qa-design-test-scenarios"
    QA_REFACTOR_TESTS = "qa-refactor-tests"
    QA_REVIEW_TESTS = "qa-review-tests"

    GO_CONFIGURE_TEST_CI = "go-configure-test-ci"
    GO_REFACTOR_AXIOM_TESTS = "go-refactor-axiom-tests"
    GO_SETUP_AXIOM = "go-setup-axiom"
    GO_WRITE_API_TESTS = "go-write-api-tests"
    GO_WRITE_GRPC_TESTS = "go-write-grpc-tests"
    GO_WRITE_ISOLATED_TESTS = "go-write-isolated-tests"

    PYTHON_CONFIGURE_TEST_CI = "python-configure-test-ci"
    PYTHON_WRITE_API_TESTS = "python-write-api-tests"
    PYTHON_WRITE_GRPC_TESTS = "python-write-grpc-tests"
    PYTHON_WRITE_ISOLATED_TESTS = "python-write-isolated-tests"
    PYTHON_WRITE_LOAD_TESTS = "python-write-load-tests"
    PYTHON_WRITE_UI_TESTS = "python-write-ui-tests"
    PYTHON_WRITE_WEBSOCKET_TESTS = "python-write-websocket-tests"

    @classmethod
    def parse_many(cls, values: Sequence[str]) -> list[Self]:
        unknown = set(values).difference(cls)
        if unknown:
            raise KitError(f"Unknown skills: {', '.join(sorted(unknown))}. Run 'skills list'.")

        return [cls(value) for value in values]
