from collections.abc import Sequence

from qa_agent_kit.errors import KitError
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.models.skills.names import SkillName


def parse_language(value: str) -> Language:
    try:
        return Language(value)
    except ValueError:
        raise KitError(f"Unknown language: {value}. Available: {', '.join(Language)}.") from None


def parse_skill_names(values: Sequence[str]) -> list[SkillName]:
    unknown = set(values).difference(SkillName)
    if unknown:
        raise KitError(f"Unknown skills: {', '.join(sorted(unknown))}. Run 'skills list'.")

    return [SkillName(value) for value in values]


def parse_server_name(value: str) -> MCPServerName:
    try:
        return MCPServerName(value)
    except ValueError:
        raise KitError(f"Unknown MCP server: {value}. Run 'mcp list'.") from None
