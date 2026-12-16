import pytest

from qa_agent_kit.adapters.claude_code import ClaudeCodeAdapter
from qa_agent_kit.adapters.codex import CodexAdapter
from qa_agent_kit.adapters.cursor import CursorAdapter
from qa_agent_kit.adapters.gigacode import GigaCodeAdapter
from qa_agent_kit.adapters.json import JSONAdapter
from qa_agent_kit.adapters.qwen_code import QwenCodeAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.services.mcp.schema import MCPServerSchema


def test_client_auth_formats() -> None:
    server = MCPServerSchema(
        name="docs", description="Docs", url="https://example.com/mcp", bearer_token_env="TOKEN"
    )
    assert CodexAdapter().server_config(server) == {
        "url": server.url,
        "bearer_token_env_var": "TOKEN",
    }
    assert ClaudeCodeAdapter().server_config(server) == {
        "url": server.url,
        "type": "http",
        "headers": {"Authorization": "Bearer ${TOKEN}"},
    }
    assert CursorAdapter().server_config(server) == {
        "url": server.url,
        "headers": {"Authorization": "Bearer ${env:TOKEN}"},
    }


def test_invalid_toml_has_actionable_error() -> None:
    with pytest.raises(KitError, match="Cannot read Codex"):
        CodexAdapter().merge_config("[broken", {"docs": {"url": "https://example.com"}})


def test_codex_tool_selection_is_preserved() -> None:
    server = MCPServerSchema(
        name="instance",
        description="Test instance",
        url="https://example.com/mcp",
        enabled_tools=["read_record"],
        header_env={"Authorization": "API_TOKEN"},
    )
    entry = CodexAdapter().server_config(server)
    assert entry["enabled_tools"] == ["read_record"]
    assert entry["env_http_headers"] == {"Authorization": "API_TOKEN"}


@pytest.mark.parametrize("adapter", [GigaCodeAdapter(), QwenCodeAdapter()])
def test_settings_clients_use_streamable_http_and_env_references(adapter: JSONAdapter) -> None:
    server = MCPServerSchema(
        name="docs",
        description="Docs",
        url="https://example.com/mcp",
        bearer_token_env="TOKEN",
        header_env={"X-Workspace": "WORKSPACE"},
    )
    assert adapter.server_config(server) == {
        "httpUrl": "https://example.com/mcp",
        "headers": {"Authorization": "Bearer ${TOKEN}", "X-Workspace": "${WORKSPACE}"},
    }


@pytest.mark.parametrize("adapter", [GigaCodeAdapter(), QwenCodeAdapter()])
def test_settings_clients_use_stdio_for_local_servers(adapter: JSONAdapter) -> None:
    server = MCPServerSchema(
        name="browser", description="Browser", command="npx", args=["-y", "example-mcp"]
    )
    assert adapter.server_config(server) == {"command": "npx", "args": ["-y", "example-mcp"]}
