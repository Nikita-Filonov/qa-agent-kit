from abc import ABC, abstractmethod
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from qa_agent_kit.errors import KitError
from qa_agent_kit.services.mcp.schema import MCPServerSchema


class AgentAdapter(ABC):
    skills_directory: Path
    mcp_path: Path

    @abstractmethod
    def server_config(self, server: MCPServerSchema) -> dict[str, Any]: ...

    @abstractmethod
    def merge_config(self, original: str | None, entries: dict[str, dict[str, Any]]) -> str: ...


def new_entries(
    current: Mapping[str, Any],
    entries: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    for name, entry in entries.items():
        if name in current and current[name] != entry:
            raise KitError(
                f"MCP server '{name}' already has different settings. Existing configuration was kept."
            )
    return {name: entry for name, entry in entries.items() if name not in current}
