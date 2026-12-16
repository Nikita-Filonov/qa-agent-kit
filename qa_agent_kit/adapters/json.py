import json
from typing import Any

from qa_agent_kit.adapters.base import AgentAdapter, new_entries
from qa_agent_kit.errors import KitError
from qa_agent_kit.services.mcp.schema import MCPServerSchema


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise KitError(f"Duplicate JSON key: {key}. Existing configuration was kept.")
        result[key] = value

    return result


class JSONAdapter(AgentAdapter):
    environment_prefix = ""
    include_transport = False

    def server_config(self, server: MCPServerSchema) -> dict[str, Any]:
        entry = self._build_connection(server)
        headers = self._build_headers(server)
        if headers:
            entry["headers"] = headers

        return entry

    def merge_config(self, original: str | None, entries: dict[str, dict[str, Any]]) -> str:
        document = self._parse_config(original)
        current = self._get_servers(document)
        additions = new_entries(current, entries)
        if not additions and original is not None:
            return original

        document.setdefault("mcpServers", {}).update(additions)
        return json.dumps(document, indent=2, ensure_ascii=False) + "\n"

    def _build_connection(self, server: MCPServerSchema) -> dict[str, Any]:
        entry: dict[str, Any] = {"url": server.url}
        if server.command is not None:
            entry = {"command": server.command, "args": server.args}
        if self.include_transport:
            entry["type"] = "stdio" if server.command else "http"

        return entry

    def _build_headers(self, server: MCPServerSchema) -> dict[str, str]:
        headers = {name: self._variable(value) for name, value in server.header_env.items()}
        if server.bearer_token_env:
            headers["Authorization"] = "Bearer " + self._variable(server.bearer_token_env)

        return headers

    def _variable(self, name: str) -> str:
        return "${" + self.environment_prefix + name + "}"

    @staticmethod
    def _parse_config(original: str | None) -> dict[str, Any]:
        if original is None:
            return {}

        try:
            document = json.loads(original, object_pairs_hook=unique_object)
        except ValueError as error:
            raise KitError(f"Cannot read MCP JSON configuration: {error}") from error

        if not isinstance(document, dict):
            raise KitError("MCP configuration must be a JSON object.")

        return document

    @staticmethod
    def _get_servers(document: dict[str, Any]) -> dict[str, Any]:
        servers = document.get("mcpServers", {})
        if not isinstance(servers, dict):
            raise KitError("mcpServers must be a JSON object.")

        return servers
