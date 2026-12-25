from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit import config
from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.libs.files.directories import project_directory
from qa_agent_kit.libs.files.files import FileUpdate, WriteStatus, read_file
from qa_agent_kit.models.mcp.connection import MCPConnection
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.catalog import MCPCatalog


@dataclass(frozen=True)
class MCPInstallation:
    path: Path
    server: MCPServerName
    status: WriteStatus


class MCPService:
    def __init__(self, root: Path | None = None) -> None:
        self.catalog = MCPCatalog((root or config.CONTENT_ROOT) / "mcp")

    def install(
        self,
        project: Path,
        adapter: AgentAdapter,
        name: MCPServerName,
        url: str | None = None,
        dry_run: bool = False,
    ) -> MCPInstallation:
        server = self.catalog.get_server(name, url=url)
        update = _prepare_config(project, adapter, server)

        status = update.apply(dry_run=dry_run)
        return MCPInstallation(path=update.path, server=server.name, status=status)


def _prepare_config(project: Path, adapter: AgentAdapter, server: MCPConnection) -> FileUpdate:
    path = project_directory(project) / adapter.mcp_path
    previous = read_file(path)
    original = previous.decode("utf-8") if previous is not None else None

    content = adapter.merge_config(original, server).encode("utf-8")
    return FileUpdate(path=path, content=content, previous=previous)
