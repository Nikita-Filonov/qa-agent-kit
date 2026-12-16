from collections.abc import MutableMapping
from pathlib import Path
from typing import Any

import tomlkit
from tomlkit.exceptions import ParseError
from tomlkit.toml_document import TOMLDocument

from qa_agent_kit.adapters.base import AgentAdapter, new_entries
from qa_agent_kit.errors import KitError
from qa_agent_kit.services.mcp.schema import MCPServerSchema


class CodexAdapter(AgentAdapter):
    skills_directory = Path(".agents/skills")
    mcp_path = Path(".codex/config.toml")

    def server_config(self, server: MCPServerSchema) -> dict[str, Any]:
        entry: dict[str, Any] = {"url": server.url}
        if server.command is not None:
            entry = {"command": server.command, "args": server.args}

        if server.bearer_token_env:
            entry["bearer_token_env_var"] = server.bearer_token_env
        if server.header_env:
            entry["env_http_headers"] = server.header_env
        if server.enabled_tools is not None:
            entry["enabled_tools"] = server.enabled_tools

        return entry

    def merge_config(self, original: str | None, entries: dict[str, dict[str, Any]]) -> str:
        document = _parse_config(original)
        current = _get_servers(document)
        additions = new_entries(current, entries)
        if not additions and original is not None:
            return original

        if "mcp_servers" not in document:
            document["mcp_servers"] = tomlkit.table()
        for name, entry in additions.items():
            document["mcp_servers"][name] = entry

        return tomlkit.dumps(document)


def _parse_config(original: str | None) -> TOMLDocument:
    if original is None:
        return tomlkit.document()

    try:
        return tomlkit.parse(original)
    except ParseError as error:
        raise KitError(f"Cannot read Codex configuration: {error}") from error


def _get_servers(document: TOMLDocument) -> MutableMapping[str, Any]:
    servers = document.get("mcp_servers", {})
    if not isinstance(servers, MutableMapping):
        raise KitError("Codex mcp_servers must be a TOML table.")

    return servers
