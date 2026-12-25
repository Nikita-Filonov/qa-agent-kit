from typing import Literal

from qa_agent_kit.models.mcp.connection import HTTPServer, LocalServer, MCPConnection, RemoteServer


class InstanceServer(HTTPServer):
    requires_url: Literal[True]

    def resolve(self, url: str) -> RemoteServer:
        return RemoteServer(
            name=self.name,
            description=self.description,
            url=url,
            enabled_tools=self.enabled_tools,
            bearer_token_env=self.bearer_token_env,
            header_env=self.header_env,
        )


MCPDefinition = MCPConnection | InstanceServer


def parse_definition(data: object) -> MCPDefinition:
    if not isinstance(data, dict):
        raise ValueError("Expected a YAML mapping.")

    if "command" in data:
        if "url" in data or "requires_url" in data:
            raise ValueError("Use either a command or a remote URL.")
        if "header_env" in data or "bearer_token_env" in data:
            raise ValueError("HTTP authentication requires a remote server.")
        return LocalServer.model_validate(data)

    if "args" in data:
        raise ValueError("Command arguments require a command.")
    if "requires_url" in data:
        return InstanceServer.model_validate(data)
    if "url" not in data:
        raise ValueError("A remote URL is required.")

    return RemoteServer.model_validate(data)
