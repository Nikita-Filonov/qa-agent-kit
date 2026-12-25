import json
import math
from decimal import Decimal, InvalidOperation

from qa_agent_kit.adapters.base import AgentAdapter, ServerEntrySchema, add_server
from qa_agent_kit.adapters.json.schema import (
    JSONLocalServerSchema,
    JSONRemoteServerSchema,
    SettingsRemoteServerSchema,
)
from qa_agent_kit.errors import KitError
from qa_agent_kit.models.mcp.connection import LocalServer, MCPConnection, RemoteServer


class JSONAdapter(AgentAdapter):
    environment_prefix = ""
    include_transport = False

    def merge_config(self, original: str | None, server: MCPConnection) -> str:
        document = _parse_config(original)
        servers = document.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            raise KitError("mcpServers must be a JSON object.")

        entry = self._build_entry(server)
        changed = add_server(servers, server.name, entry)
        if original is not None and not changed:
            return original
        return _serialize_config(document)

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


def _parse_config(original: str | None) -> dict[str, object]:
    if original is None:
        return {}

    try:
        document = json.loads(
            original,
            object_pairs_hook=_unique_object,
            parse_constant=_parse_number,
            parse_float=_parse_number,
        )
    except ValueError as error:
        raise KitError(f"Cannot read MCP JSON configuration: {error}") from error

    if not isinstance(document, dict):
        raise KitError("MCP configuration must be a JSON object.")

    return document


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise KitError(f"Duplicate JSON key: {key}. Existing configuration was kept.")
        result[key] = value

    return result


def _parse_number(raw: str) -> Decimal:
    if not math.isfinite(float(raw)):
        raise KitError("Cannot preserve non-finite numbers in MCP JSON configuration.")
    try:
        return Decimal(raw)
    except InvalidOperation:
        raise KitError("Invalid number in MCP JSON configuration.") from None


def _serialize_config(document: dict[str, object]) -> str:
    text = json.dumps(
        document, indent=2, ensure_ascii=False, allow_nan=False, default=_serialize_number
    )
    return text + "\n"


def _serialize_number(value: Decimal) -> float:
    # Only a changed document needs a lossless round trip through the JSON encoder.
    number = float(value)
    if Decimal(str(number)) != value:
        raise KitError("Cannot preserve number precision in MCP JSON configuration.")
    return number
