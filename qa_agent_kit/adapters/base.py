from abc import ABC, abstractmethod
from collections.abc import MutableMapping
from pathlib import Path

from pydantic import BaseModel

from qa_agent_kit.errors import KitError
from qa_agent_kit.models.mcp.connection import MCPConnection
from qa_agent_kit.models.mcp.names import MCPServerName


class ServerEntrySchema(BaseModel, extra="forbid", frozen=True):
    """A client configuration entry ready for serialization."""


class AgentAdapter(ABC):
    skills_directory: Path
    mcp_path: Path

    @abstractmethod
    def merge_config(self, original: str | None, server: MCPConnection) -> str: ...


def add_server(
    servers: MutableMapping[str, object], name: MCPServerName, entry: ServerEntrySchema
) -> bool:
    """Add an entry in place and report whether the document changed."""
    settings = entry.model_dump(by_alias=True, exclude_none=True)
    if name.value not in servers:
        servers[name.value] = settings
        return True

    if servers[name.value] != settings:
        raise KitError(
            f"MCP server '{name}' already has different settings. Existing configuration was kept."
        )
    return False
