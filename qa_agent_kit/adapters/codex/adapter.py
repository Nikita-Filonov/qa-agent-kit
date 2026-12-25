from collections.abc import MutableMapping
from pathlib import Path

import tomlkit
from tomlkit.exceptions import TOMLKitError
from tomlkit.toml_document import TOMLDocument

from qa_agent_kit.adapters.base import AgentAdapter, add_server
from qa_agent_kit.adapters.codex.schema import CodexLocalServerSchema, CodexRemoteServerSchema
from qa_agent_kit.errors import KitError
from qa_agent_kit.models.mcp.connection import LocalServer, MCPConnection


class CodexAdapter(AgentAdapter):
    skills_directory = Path(".agents/skills")
    mcp_path = Path(".codex/config.toml")

    def merge_config(self, original: str | None, server: MCPConnection) -> str:
        document = _parse_config(original)
        servers = _server_table(document)
        entry = _build_entry(server)

        changed = add_server(servers, server.name, entry)
        if original is not None and not changed:
            return original
        return tomlkit.dumps(document)


def _parse_config(original: str | None) -> TOMLDocument:
    if original is None:
        return tomlkit.document()

    try:
        return tomlkit.parse(original)
    except TOMLKitError:
        raise KitError(
            "Cannot read Codex configuration. Check TOML syntax and duplicate keys."
        ) from None


def _server_table(document: TOMLDocument) -> MutableMapping[str, object]:
    if "mcp_servers" not in document:
        document["mcp_servers"] = tomlkit.table()

    servers = document["mcp_servers"]
    if not isinstance(servers, MutableMapping):
        raise KitError("Codex mcp_servers must be a TOML table.")
    return servers


def _build_entry(server: MCPConnection) -> CodexLocalServerSchema | CodexRemoteServerSchema:
    if isinstance(server, LocalServer):
        return CodexLocalServerSchema(
            command=server.command, args=server.args, enabled_tools=server.enabled_tools
        )

    return CodexRemoteServerSchema(
        url=server.url,
        bearer_token_env_var=server.bearer_token_env,
        env_http_headers=server.header_env or None,
        enabled_tools=server.enabled_tools,
    )
