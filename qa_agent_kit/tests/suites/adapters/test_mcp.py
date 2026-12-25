import json
import tomllib

import pytest

from qa_agent_kit.adapters.claude_code.adapter import ClaudeCodeAdapter
from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.adapters.cursor.adapter import CursorAdapter
from qa_agent_kit.adapters.gigacode.adapter import GigaCodeAdapter
from qa_agent_kit.adapters.json.adapter import JSONAdapter
from qa_agent_kit.adapters.qwen_code.adapter import QwenCodeAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.models.mcp.connection import LocalServer, RemoteServer
from qa_agent_kit.models.mcp.names import MCPServerName


def test_client_auth_formats() -> None:
    server = RemoteServer(
        name=MCPServerName.CONTEXT7,
        description="Docs",
        url="https://example.com/mcp",
        bearer_token_env="TOKEN",
    )
    codex = tomllib.loads(CodexAdapter().merge_config(None, server))
    claude = json.loads(ClaudeCodeAdapter().merge_config(None, server))
    cursor = json.loads(CursorAdapter().merge_config(None, server))

    assert codex["mcp_servers"]["context7"] == {
        "url": server.url,
        "bearer_token_env_var": "TOKEN",
    }
    assert claude["mcpServers"]["context7"] == {
        "url": server.url,
        "type": "http",
        "headers": {"Authorization": "Bearer ${TOKEN}"},
    }
    assert cursor["mcpServers"]["context7"] == {
        "url": server.url,
        "headers": {"Authorization": "Bearer ${env:TOKEN}"},
    }


def test_invalid_toml_has_actionable_error() -> None:
    server = RemoteServer(
        name=MCPServerName.CONTEXT7, description="Docs", url="https://example.com"
    )
    with pytest.raises(KitError, match="Cannot read Codex"):
        CodexAdapter().merge_config("[broken", server)


def test_codex_tool_selection_is_preserved() -> None:
    server = RemoteServer(
        name=MCPServerName.GITLAB,
        description="Test instance",
        url="https://example.com/mcp",
        enabled_tools=["read_record"],
        header_env={"Authorization": "API_TOKEN"},
    )
    document = tomllib.loads(CodexAdapter().merge_config(None, server))
    entry = document["mcp_servers"]["gitlab"]
    assert entry["enabled_tools"] == ["read_record"]
    assert entry["env_http_headers"] == {"Authorization": "API_TOKEN"}


@pytest.mark.parametrize("adapter", [GigaCodeAdapter(), QwenCodeAdapter()])
def test_settings_clients_use_streamable_http_and_env_references(adapter: JSONAdapter) -> None:
    server = RemoteServer(
        name=MCPServerName.CONTEXT7,
        description="Docs",
        url="https://example.com/mcp",
        bearer_token_env="TOKEN",
        header_env={"X-Workspace": "WORKSPACE"},
    )
    document = json.loads(adapter.merge_config(None, server))
    assert document["mcpServers"]["context7"] == {
        "httpUrl": "https://example.com/mcp",
        "headers": {"Authorization": "Bearer ${TOKEN}", "X-Workspace": "${WORKSPACE}"},
    }


@pytest.mark.parametrize("adapter", [GigaCodeAdapter(), QwenCodeAdapter()])
def test_settings_clients_use_stdio_for_local_servers(adapter: JSONAdapter) -> None:
    server = LocalServer(
        name=MCPServerName.PLAYWRIGHT,
        description="Browser",
        command="npx",
        args=["-y", "example-mcp"],
    )
    document = json.loads(adapter.merge_config(None, server))
    assert document["mcpServers"]["playwright"] == {"command": "npx", "args": ["-y", "example-mcp"]}


def test_local_transport_is_client_specific() -> None:
    server = LocalServer(
        name=MCPServerName.PLAYWRIGHT, description="Browser", command="npx", enabled_tools=[]
    )
    codex = tomllib.loads(CodexAdapter().merge_config(None, server))
    claude = json.loads(ClaudeCodeAdapter().merge_config(None, server))
    cursor = json.loads(CursorAdapter().merge_config(None, server))

    expected = {"command": "npx", "args": []}
    assert codex["mcp_servers"]["playwright"] == {**expected, "enabled_tools": []}
    assert claude["mcpServers"]["playwright"] == {**expected, "type": "stdio"}
    assert cursor["mcpServers"]["playwright"] == expected
