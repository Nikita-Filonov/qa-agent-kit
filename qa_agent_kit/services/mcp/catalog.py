from pathlib import Path

from pydantic import ValidationError

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.yaml import load_yaml
from qa_agent_kit.services.mcp.schema import MCPServerSchema


class MCPCatalog:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def servers(self) -> dict[str, MCPServerSchema]:
        servers: dict[str, MCPServerSchema] = {}
        for path in sorted(self.directory.glob("*.yaml")):
            server = _load_server(path)
            if server.name in servers:
                raise KitError(f"Duplicate MCP server name: {server.name} ({path})")

            servers[server.name] = server

        return servers

    def get_server(self, name: str, url: str | None = None) -> MCPServerSchema:
        server = self.servers().get(name)
        if server is None:
            raise KitError(f"Unknown MCP server: {name}. Run 'mcp list'.")

        return _resolve_endpoint(server, url)


def _load_server(path: Path) -> MCPServerSchema:
    try:
        return MCPServerSchema.model_validate(load_yaml(path))
    except ValidationError as error:
        raise KitError(f"Invalid MCP server in {path}: {error}") from error


def _resolve_endpoint(server: MCPServerSchema, url: str | None) -> MCPServerSchema:
    if not server.requires_url:
        if url is not None:
            raise KitError(
                f"{server.name} already has a configured connection; --url is not needed."
            )
        return server

    if not url:
        raise KitError(f"{server.name} needs --url with your instance's MCP endpoint.")

    try:
        return MCPServerSchema.model_validate({**server.model_dump(), "url": url})
    except ValidationError as error:
        raise KitError(f"Invalid endpoint for {server.name}: {error}") from error
