from qa_agent_kit.adapters.base import AgentAdapter, ServerEntrySchema, add_server
from qa_agent_kit.adapters.json.schema import (
    JSONLocalServerSchema,
    JSONRemoteServerSchema,
    SettingsRemoteServerSchema,
)
from qa_agent_kit.adapters.json.serialization import parse_config, serialize_config
from qa_agent_kit.errors import KitError
from qa_agent_kit.models.mcp.connection import LocalServer, MCPConnection, RemoteServer


class JSONAdapter(AgentAdapter):
    environment_prefix = ""
    include_transport = False

    def merge_config(self, original: str | None, server: MCPConnection) -> str:
        document = parse_config(original)
        servers = document.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            raise KitError("mcpServers must be a JSON object.")

        entry = self._build_entry(server)
        changed = add_server(servers, server.name, entry)
        if original is not None and not changed:
            return original
        return serialize_config(document)

    def _build_entry(self, server: MCPConnection) -> ServerEntrySchema:
        if isinstance(server, LocalServer):
            return JSONLocalServerSchema(
                command=server.command,
                args=server.args,
                type="stdio" if self.include_transport else None,
            )

        return self._build_remote_entry(server)

    def _build_remote_entry(self, server: RemoteServer) -> ServerEntrySchema:
        return JSONRemoteServerSchema(
            url=server.url,
            headers=self._build_headers(server),
            type="http" if self.include_transport else None,
        )

    def _build_headers(self, server: RemoteServer) -> dict[str, str] | None:
        headers = {name: self._variable(value) for name, value in server.header_env.items()}
        if server.bearer_token_env:
            headers["Authorization"] = "Bearer " + self._variable(server.bearer_token_env)

        return headers or None

    def _variable(self, name: str) -> str:
        return "${" + self.environment_prefix + name + "}"


class SettingsJSONAdapter(JSONAdapter):
    def _build_remote_entry(self, server: RemoteServer) -> SettingsRemoteServerSchema:
        return SettingsRemoteServerSchema(http_url=server.url, headers=self._build_headers(server))
