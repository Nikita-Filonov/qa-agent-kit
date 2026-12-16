from pathlib import Path
from typing import TypeVar

from pydantic import ValidationError

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.yaml import load_yaml
from qa_agent_kit.services.mcp.schema import (
    MCPDefinitionSchema,
    MCPPresetSchema,
    MCPServerSchema,
)

Definition = TypeVar("Definition", bound=MCPDefinitionSchema)


class MCPCatalog:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def servers(self) -> dict[str, MCPServerSchema]:
        return self._load_definitions("servers", MCPServerSchema)

    def presets(self) -> dict[str, MCPPresetSchema]:
        return self._load_definitions("presets", MCPPresetSchema)

    def select(
        self, name: str | None, preset: str | None, url: str | None
    ) -> list[MCPServerSchema]:
        if name is not None and preset is not None:
            raise KitError("Choose a server name or --preset, not both.")

        if preset is not None:
            return self._select_preset(preset, url)

        if name is not None:
            server = self._require_server(self.servers(), name)
            return [self._resolve_endpoint(server, url)]

        raise KitError("Choose a server name or --preset. Run 'mcp list'.")

    def _load_definitions(self, group: str, schema: type[Definition]) -> dict[str, Definition]:
        definitions: dict[str, Definition] = {}
        for path in sorted((self.directory / group).glob("*.yaml")):
            try:
                definition = schema.model_validate(load_yaml(path))
            except ValidationError as error:
                raise KitError(f"Invalid MCP definition in {path}: {error}") from error

            if definition.name in definitions:
                raise KitError(f"Duplicate MCP {group} name: {definition.name} ({path})")

            definitions[definition.name] = definition

        return definitions

    def _select_preset(self, name: str, url: str | None) -> list[MCPServerSchema]:
        if url is not None:
            raise KitError("Use --url with an individual server, not a preset.")

        preset = self.presets().get(name)
        if preset is None:
            raise KitError(f"Unknown MCP preset: {name}. Run 'mcp list'.")

        servers = self.servers()
        selected = []
        for server_name in dict.fromkeys(preset.servers):
            server = self._require_server(servers, server_name)
            selected.append(self._resolve_endpoint(server, url=None))

        return selected

    @staticmethod
    def _require_server(servers: dict[str, MCPServerSchema], name: str) -> MCPServerSchema:
        server = servers.get(name)
        if server is None:
            raise KitError(f"Unknown MCP server: {name}. Run 'mcp list'.")

        return server

    @staticmethod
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
