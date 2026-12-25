from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.libs.files.directories import project_directory
from qa_agent_kit.libs.files.files import FileUpdate, WriteStatus, read_file
from qa_agent_kit.models.mcp.connection import MCPConnection
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.catalog import load_definition, resolve_connection
from qa_agent_kit.services.mcp.schema import MCPDefinition


@dataclass(frozen=True)
class MCPInstallation:
    path: Path
    server: MCPServerName
    status: WriteStatus


class MCPService:
    def __init__(self, root: Path) -> None:
        self._directory = root / "mcp"

    def list_servers(self) -> list[MCPDefinition]:
        return [load_definition(self._directory, name) for name in MCPServerName]

    def install(
        self,
        project: Path,
        adapter: AgentAdapter,
        name: MCPServerName,
        url: str | None = None,
        dry_run: bool = False,
    ) -> MCPInstallation:
        definition = load_definition(self._directory, name)
        server = resolve_connection(definition, url)
        update = _prepare_config(project, adapter, server)

        status = update.apply(dry_run=dry_run)
        return MCPInstallation(path=update.path, server=server.name, status=status)


def _prepare_config(project: Path, adapter: AgentAdapter, server: MCPConnection) -> FileUpdate:
    path = project_directory(project) / adapter.mcp_path
    previous = read_file(path)
    original = previous.decode("utf-8") if previous is not None else None

    content = adapter.merge_config(original, server).encode("utf-8")
    return FileUpdate(path=path, content=content, previous=previous)
