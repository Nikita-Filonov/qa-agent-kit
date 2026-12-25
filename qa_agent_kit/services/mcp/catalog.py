from pathlib import Path

from pydantic import ValidationError

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.libs.yaml.loader import load_yaml
from qa_agent_kit.models.mcp.connection import MCPConnection, RemoteServer
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.schema import InstanceServer, MCPDefinition, parse_definition


class MCPCatalog:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def servers(self) -> dict[MCPServerName, MCPDefinition]:
        return {name: self._load_definition(name) for name in MCPServerName}

    def get_server(self, name: MCPServerName, url: str | None = None) -> MCPConnection:
        server = self._load_definition(name)
        if isinstance(server, InstanceServer):
            return _resolve_instance(server, url)

        if url is not None:
            raise KitError(f"{name} already has a configured connection; --url is not needed.")
        return server

    def _load_definition(self, name: MCPServerName) -> MCPDefinition:
        validate_directory(self.directory)
        path = self.directory / f"{name.value}.yaml"
        if path.is_symlink() or not path.is_file():
            raise KitError(f"Expected a regular MCP definition: {path}")

        try:
            server = parse_definition(load_yaml(path))
        except (ValueError, KitError) as error:
            raise KitError(f"Invalid MCP server in {path}: {error}") from error

        if server.name != name:
            raise KitError(f"Expected MCP server '{name}' in {path}, found '{server.name}'.")
        return server


def _resolve_instance(server: InstanceServer, url: str | None) -> RemoteServer:
    if not url:
        raise KitError(f"{server.name} needs --url with your instance's MCP endpoint.")

    try:
        return server.resolve(url)
    except ValidationError:
        raise KitError(
            f"Invalid endpoint for {server.name}. Use an HTTP or HTTPS URL without credentials."
        ) from None
