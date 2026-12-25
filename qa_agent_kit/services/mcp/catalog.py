from pathlib import Path

from pydantic import ValidationError

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.libs.yaml.loader import load_yaml
from qa_agent_kit.models.mcp.connection import MCPConnection
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.schema import InstanceServer, MCPDefinition, parse_definition


def load_definition(directory: Path, name: MCPServerName) -> MCPDefinition:
    validate_directory(directory)
    path = directory / f"{name.value}.yaml"
    if path.is_symlink() or not path.is_file():
        raise KitError(f"Expected a regular MCP definition: {path}")

    try:
        server = parse_definition(load_yaml(path))
    except (ValueError, KitError) as error:
        raise KitError(f"Invalid MCP server in {path}: {error}") from error

    if server.name != name:
        raise KitError(f"Expected MCP server '{name}' in {path}, found '{server.name}'.")

    return server


def resolve_connection(server: MCPDefinition, url: str | None) -> MCPConnection:
    if not isinstance(server, InstanceServer):
        if url is not None:
            raise KitError(f"{server.name} already has a configured endpoint.")
        return server

    if not url:
        raise KitError(f"{server.name} requires an instance URL.")

    try:
        return server.resolve(url)
    except ValidationError:
        raise KitError(
            f"Invalid endpoint for {server.name}. Use an HTTP or HTTPS URL without credentials."
        ) from None
