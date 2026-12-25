import json
import tomllib
from pathlib import Path

import pytest

from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.adapters.cursor.adapter import CursorAdapter
from qa_agent_kit.adapters.gigacode.adapter import GigaCodeAdapter
from qa_agent_kit.adapters.json.adapter import JSONAdapter
from qa_agent_kit.adapters.qwen_code.adapter import QwenCodeAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.service import MCPService


def test_install_and_repeat(mcp_service: MCPService, project: Path, adapter: AgentAdapter) -> None:
    result = mcp_service.install(project, adapter, name=MCPServerName.PLAYWRIGHT)
    assert result.status is WriteStatus.CREATED

    added = mcp_service.install(project, adapter, name=MCPServerName.CONTEXT7)
    assert added.status is WriteStatus.UPDATED
    original = result.path.read_bytes()

    repeated = mcp_service.install(project, adapter, name=MCPServerName.CONTEXT7)
    assert repeated.status is WriteStatus.UNCHANGED
    assert result.path.read_bytes() == original

    data = (
        tomllib.loads(original.decode()) if result.path.suffix == ".toml" else json.loads(original)
    )
    servers = data.get("mcp_servers", data.get("mcpServers"))
    assert isinstance(servers, dict)
    assert set(servers) == {"playwright", "context7"}
    assert servers["playwright"]["command"] == "node"


def test_merge_preserves_toml_settings_and_comments(mcp_service: MCPService, project: Path) -> None:
    path = project / ".codex/config.toml"
    path.parent.mkdir()
    path.write_text(
        '# User preferences\nmodel = "custom-model" # keep this\n\n[mcp_servers.existing]\ncommand="custom"\n'
    )
    result = mcp_service.install(project, CodexAdapter(), name=MCPServerName.CONTEXT7)
    assert result.status is WriteStatus.UPDATED
    text = path.read_text()
    assert "# User preferences" in text and "# keep this" in text
    data = tomllib.loads(text)
    assert data["model"] == "custom-model"
    assert data["mcp_servers"]["existing"] == {"command": "custom"}
    assert data["mcp_servers"]["context7"]["bearer_token_env_var"] == "DOCS_TOKEN"


@pytest.mark.parametrize(
    ("adapter", "token_reference"),
    [
        (CursorAdapter(), "Bearer ${env:DOCS_TOKEN}"),
        (GigaCodeAdapter(), "Bearer ${DOCS_TOKEN}"),
        (QwenCodeAdapter(), "Bearer ${DOCS_TOKEN}"),
    ],
)
def test_merge_preserves_json_settings_and_env_references(
    mcp_service: MCPService,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    adapter: JSONAdapter,
    token_reference: str,
) -> None:
    path = project / adapter.mcp_path
    path.parent.mkdir()
    path.write_text(
        json.dumps(
            {
                "custom": {"keep": True, "limit": 1.25},
                "mcpServers": {"existing": {"command": "custom"}},
            }
        )
    )
    monkeypatch.setenv("DOCS_TOKEN", "never-write-this-value")
    mcp_service.install(project, adapter, name=MCPServerName.CONTEXT7)
    data = json.loads(path.read_text())
    assert data["custom"] == {"keep": True, "limit": 1.25}
    assert data["mcpServers"]["existing"] == {"command": "custom"}
    assert data["mcpServers"]["context7"]["headers"]["Authorization"] == token_reference
    assert "never-write-this-value" not in path.read_text()


def test_conflict_keeps_original_bytes(mcp_service: MCPService, project: Path) -> None:
    path = project / ".codex/config.toml"
    path.parent.mkdir()
    original = b'[mcp_servers.context7]\nurl="https://different.example/mcp"\n'
    path.write_bytes(original)
    with pytest.raises(KitError, match="different settings"):
        mcp_service.install(project, CodexAdapter(), name=MCPServerName.CONTEXT7)
    assert path.read_bytes() == original


@pytest.mark.parametrize(
    ("adapter", "content", "error"),
    [
        pytest.param(
            CursorAdapter(),
            b'{"mcpServers": []}',
            "mcpServers must be a JSON object",
            id="json-server-list",
        ),
        pytest.param(
            CursorAdapter(),
            b'{"mcpServers":{},"mcpServers":{}}',
            "Duplicate JSON key: mcpServers",
            id="duplicate-json-key",
        ),
        pytest.param(
            CursorAdapter(),
            b"{broken",
            "Cannot read MCP JSON configuration",
            id="malformed-json",
        ),
        pytest.param(
            CursorAdapter(),
            b"[]",
            "MCP configuration must be a JSON object",
            id="json-root-list",
        ),
        pytest.param(
            CodexAdapter(),
            b'mcp_servers = "legacy"\n',
            "mcp_servers must be a TOML table",
            id="scalar-toml-server-table",
        ),
    ],
)
def test_invalid_config_is_never_replaced(
    mcp_service: MCPService, project: Path, adapter: AgentAdapter, content: bytes, error: str
) -> None:
    path = project / adapter.mcp_path
    path.parent.mkdir()
    path.write_bytes(content)

    with pytest.raises(KitError, match=error):
        mcp_service.install(project, adapter, name=MCPServerName.PLAYWRIGHT)

    assert path.read_bytes() == content


def test_instance_endpoint_is_explicit(mcp_service: MCPService, project: Path) -> None:
    with pytest.raises(KitError, match="requires an instance URL"):
        mcp_service.install(project, CodexAdapter(), name=MCPServerName.GITLAB)
    assert list(project.iterdir()) == []

    result = mcp_service.install(
        project, CodexAdapter(), name=MCPServerName.GITLAB, url="https://example.com/api/mcp"
    )
    server = tomllib.loads(result.path.read_text())["mcp_servers"]["gitlab"]
    assert server["url"] == "https://example.com/api/mcp"
    assert server["env_http_headers"] == {"Authorization": "INSTANCE_TOKEN"}


def test_dry_run_leaves_no_config(mcp_service: MCPService, project: Path) -> None:
    result = mcp_service.install(
        project, CodexAdapter(), name=MCPServerName.PLAYWRIGHT, dry_run=True
    )
    assert result.status is WriteStatus.CREATED
    assert list(project.iterdir()) == []


@pytest.mark.parametrize(
    ("name", "status"),
    [("playwright", WriteStatus.UPDATED), ("context7", WriteStatus.UNCHANGED)],
)
def test_dry_run_preserves_existing_config(
    mcp_service: MCPService, project: Path, name: str, status: WriteStatus
) -> None:
    adapter = CodexAdapter()
    path = mcp_service.install(project, adapter, name=MCPServerName.CONTEXT7).path
    original = b"# Keep this comment\n" + path.read_bytes()
    path.write_bytes(original)

    result = mcp_service.install(project, adapter, name=MCPServerName(name), dry_run=True)

    assert result.status is status
    assert path.read_bytes() == original
    assert list(path.parent.iterdir()) == [path]


@pytest.mark.parametrize("adapter", [GigaCodeAdapter(), QwenCodeAdapter()])
def test_settings_conflict_preserves_preferences(
    mcp_service: MCPService, project: Path, adapter: JSONAdapter
) -> None:
    path = project / adapter.mcp_path
    path.parent.mkdir()
    original = (
        '{"model":{"name":"custom"},"mcpServers":{"context7":{"url":"https://example.com/sse"}}}'
    )
    path.write_text(original)
    with pytest.raises(KitError, match="different settings"):
        mcp_service.install(project, adapter, name=MCPServerName.CONTEXT7)
    assert path.read_text() == original


@pytest.mark.parametrize("value", ["1e400", "Infinity", "NaN"])
def test_nonfinite_preferences_are_never_rewritten(
    mcp_service: MCPService, project: Path, value: str
) -> None:
    adapter = CursorAdapter()
    path = project / adapter.mcp_path
    path.parent.mkdir()
    original = f'{{"limit":{value}}}'.encode()
    path.write_bytes(original)

    with pytest.raises(KitError, match="non-finite"):
        mcp_service.install(project, adapter, MCPServerName.PLAYWRIGHT)

    assert path.read_bytes() == original


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", "1e400"])
def test_nonfinite_preferences_fail_even_for_unchanged_server(
    mcp_service: MCPService, project: Path, value: str
) -> None:
    adapter = CursorAdapter()
    path = mcp_service.install(project, adapter, MCPServerName.PLAYWRIGHT).path
    original = b'{"limit":' + value.encode() + b"," + path.read_bytes()[1:]
    path.write_bytes(original)

    with pytest.raises(KitError, match="non-finite"):
        mcp_service.install(project, adapter, MCPServerName.PLAYWRIGHT, dry_run=True)

    assert path.read_bytes() == original


@pytest.mark.parametrize("number", ["1e-400", "0.1234567890123456789"])
def test_lossy_json_merge_preserves_original(
    mcp_service: MCPService, project: Path, number: str
) -> None:
    adapter = CursorAdapter()
    path = project / adapter.mcp_path
    path.parent.mkdir()
    original = f'{{"preferences":{{"limit":{number}}}}}'.encode()
    path.write_bytes(original)

    with pytest.raises(KitError, match="precision"):
        mcp_service.install(project, adapter, MCPServerName.PLAYWRIGHT)
    assert path.read_bytes() == original


@pytest.mark.parametrize("number", ["1e-400", "0.1234567890123456789", "1.25"])
def test_unchanged_entry_preserves_original_number_literal(
    mcp_service: MCPService, project: Path, number: str
) -> None:
    adapter = CursorAdapter()
    path = mcp_service.install(project, adapter, MCPServerName.PLAYWRIGHT).path
    original = b'{"limit":' + number.encode() + b"," + path.read_bytes()[1:]
    path.write_bytes(original)

    result = mcp_service.install(project, adapter, MCPServerName.PLAYWRIGHT)

    assert result.status is WriteStatus.UNCHANGED
    assert path.read_bytes() == original
