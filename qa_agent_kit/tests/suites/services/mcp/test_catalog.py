from pathlib import Path

import pytest
import yaml

from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.service import MCPService


@pytest.mark.parametrize(
    "definition",
    [
        "name: [broken",
        "name: context7\0",
        "name: context7\nname: duplicate\n",
        "name: context7\ndescription: Docs\nurl: https://example.com\nheader_env:\n  42: TOKEN\n",
        "name: context7\ndescription: Docs\nurl: https://example.com\nheader_env:\n  Token: FIRST\n  Token: SECOND\n",
        "!!python/object/apply:builtins.str [hello]",
        "[]",
        "",
        "name: context7\ndescription: Docs\nurl: https://example.com\nunknown: true\n",
    ],
)
def test_invalid_yaml_definition_preserves_config(
    mcp_service: MCPService, catalog: Path, project: Path, definition: str
) -> None:
    (catalog / "mcp/context7.yaml").write_text(definition)
    config = project / ".codex/config.toml"
    config.parent.mkdir()
    config.write_text('# Keep my settings\nmodel = "existing"\n')
    original = config.read_bytes()

    with pytest.raises(KitError, match=r"context7\.yaml"):
        mcp_service.install(project, CodexAdapter(), name=MCPServerName.CONTEXT7)
    assert config.read_bytes() == original


def test_duplicate_server_name_is_reported(mcp_service: MCPService, catalog: Path) -> None:
    source = catalog / "mcp/playwright.yaml"
    (source.parent / "github.yaml").write_bytes(source.read_bytes())
    with pytest.raises(KitError, match="Expected MCP server.*github.*playwright"):
        mcp_service.catalog.servers()


@pytest.mark.parametrize(
    "name,url",
    [
        ("context7", "https://example.com"),
        ("gitlab", "not-a-url"),
        ("gitlab", "https://user:password@example.com/mcp"),
    ],
)
def test_invalid_endpoint_selection_writes_nothing(
    mcp_service: MCPService, project: Path, name: str, url: str
) -> None:
    with pytest.raises(KitError):
        mcp_service.install(project, CodexAdapter(), name=MCPServerName.parse(name), url=url)
    assert list(project.iterdir()) == []


@pytest.mark.parametrize(
    ("connection", "error"),
    [
        pytest.param({}, "A remote URL is required", id="missing-transport"),
        pytest.param({"command": "  "}, "Use either a command or a remote URL", id="blank-command"),
        pytest.param(
            {"command": "node", "url": "https://example.com/mcp"},
            "Use either a command or a remote URL",
            id="local-and-remote",
        ),
        pytest.param(
            {"command": "node", "requires_url": True},
            "Use either a command or a remote URL",
            id="local-with-instance-url",
        ),
        pytest.param(
            {"url": "https://example.com/mcp", "args": ["server.js"]},
            "Command arguments require a command",
            id="remote-with-command-args",
        ),
        pytest.param(
            {"command": "node", "bearer_token_env": "DOCS_TOKEN"},
            "HTTP authentication requires a remote server",
            id="local-with-http-authentication",
        ),
        pytest.param(
            {
                "url": "https://example.com/mcp",
                "bearer_token_env": "DOCS_TOKEN",
                "header_env": {"authorization": "OTHER_TOKEN"},
            },
            "Choose one Authorization mechanism",
            id="duplicate-authorization",
        ),
    ],
)
def test_invalid_server_connection_does_not_create_config(
    mcp_service: MCPService,
    catalog: Path,
    project: Path,
    connection: dict[str, object],
    error: str,
) -> None:
    definition = {"name": "context7", "description": "Documentation", **connection}
    (catalog / "mcp/context7.yaml").write_text(yaml.safe_dump(definition), encoding="utf-8")

    with pytest.raises(KitError, match=error):
        mcp_service.install(project, CodexAdapter(), name=MCPServerName.CONTEXT7)

    assert list(project.iterdir()) == []


def test_install_reads_only_requested_definition(
    catalog: Path, mcp_service: MCPService, project: Path
) -> None:
    (catalog / "mcp/context7.yaml").write_text("invalid: [")
    result = mcp_service.install(project, CodexAdapter(), MCPServerName.PLAYWRIGHT)
    assert result.server is MCPServerName.PLAYWRIGHT


@pytest.mark.parametrize(
    "fields",
    [
        {"requires_url": True, "url": "https://example.com"},
        {"header_env": {"X-Token": "not a variable"}},
        {"header_env": {"X-Token": "A", "x-token": "B"}},
        {"bearer_token_env": "SYNTHETIC TOKEN"},
    ],
)
def test_rejects_ambiguous_or_invalid_server_config(
    catalog: Path,
    mcp_service: MCPService,
    project: Path,
    fields: dict[str, object],
) -> None:
    definition = {"name": "context7", "description": "Docs", "url": "https://example.com", **fields}
    (catalog / "mcp/context7.yaml").write_text(yaml.safe_dump(definition))
    with pytest.raises(KitError, match="context7.yaml") as failure:
        mcp_service.install(project, CodexAdapter(), MCPServerName.CONTEXT7)
    assert "SYNTHETIC" not in str(failure.value)
    assert not list(project.iterdir())


def test_malformed_yaml_does_not_echo_sensitive_lines(
    catalog: Path, mcp_service: MCPService
) -> None:
    path = catalog / "mcp/context7.yaml"
    path.write_text("name: context7\nurl: [unexpected-value }\n", encoding="utf-8")
    with pytest.raises(KitError, match="context7.yaml.*line 2") as error:
        mcp_service.catalog.get_server(MCPServerName.CONTEXT7)
    assert "unexpected-value" not in str(error.value)


def test_missing_definition_does_not_fall_back_to_unregistered_file(
    catalog: Path, mcp_service: MCPService, project: Path
) -> None:
    source = catalog / "mcp/context7.yaml"
    source.rename(source.with_name("other.yaml"))
    with pytest.raises(KitError, match="context7.yaml"):
        mcp_service.install(project, CodexAdapter(), MCPServerName.CONTEXT7)
    assert not list(project.iterdir())
