from pathlib import Path

from qa_agent_kit import config
from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.libs.files import FileUpdate, project_directory, read_file
from qa_agent_kit.services.mcp.catalog import MCPCatalog
from qa_agent_kit.services.mcp.schema import MCPInstallationSchema, MCPServerSchema


class MCPService:
    def __init__(self, root: Path | None = None) -> None:
        self.catalog = MCPCatalog((root or config.CONTENT_ROOT) / "mcp")

    def install(
        self,
        project: Path,
        adapter: AgentAdapter,
        name: str | None = None,
        preset: str | None = None,
        url: str | None = None,
        dry_run: bool = False,
    ) -> MCPInstallationSchema:
        servers = self.catalog.select(name=name, preset=preset, url=url)
        update = self._prepare_config(project, adapter, servers)

        status = update.apply(dry_run=dry_run)
        return MCPInstallationSchema(
            path=update.path,
            servers=[server.name for server in servers],
            status=status,
        )

    @staticmethod
    def _prepare_config(
        project: Path, adapter: AgentAdapter, servers: list[MCPServerSchema]
    ) -> FileUpdate:
        path = project_directory(project) / adapter.mcp_path
        previous = read_file(path)
        original = previous.decode("utf-8") if previous is not None else None

        entries = {server.name: adapter.server_config(server) for server in servers}
        content = adapter.merge_config(original, entries).encode("utf-8")
        return FileUpdate(path=path, content=content, previous=previous)
