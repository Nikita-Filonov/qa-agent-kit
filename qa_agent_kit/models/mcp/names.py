from enum import StrEnum
from typing import Self

from qa_agent_kit.errors import KitError


class MCPServerName(StrEnum):
    ALLURE = "allure"
    ALLURE_TESTOPS = "allure-testops"
    ATLASSIAN = "atlassian"
    CHROME_DEVTOOLS = "chrome-devtools"
    CONTEXT7 = "context7"
    GITHUB = "github"
    GITLAB = "gitlab"
    PLAYWRIGHT = "playwright"

    @classmethod
    def parse(cls, value: str) -> Self:
        try:
            return cls(value)
        except ValueError:
            raise KitError(f"Unknown MCP server: {value}. Run 'mcp list'.") from None
