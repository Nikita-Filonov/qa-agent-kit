from pathlib import Path

import pytest
import yaml

from qa_agent_kit.adapters.codex import CodexAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.services.mcp.service import MCPService


@pytest.mark.parametrize(
    "definition",
    [
        "name: [broken",
        "name: docs\nname: duplicate\n",
        "name: docs\ndescription: Docs\nurl: https://example.com\nheader_env:\n  42: TOKEN\n",
        "name: docs\ndescription: Docs\nurl: https://example.com\nheader_env:\n  Token: FIRST\n  Token: SECOND\n",
        "!!python/object/apply:builtins.str [hello]",
        "[]",
        "",
        "name: docs\ndescription: Docs\nurl: https://example.com\nunknown: true\n",
    ],
)
def test_invalid_yaml_definition_preserves_config(
    mcp_service: MCPService, catalog: Path, project: Path, definition: str
) -> None:
    (catalog / "mcp/docs.yaml").write_text(definition)
    config = project / ".codex/config.toml"
    config.parent.mkdir()
    config.write_text('# Keep my settings\nmodel = "existing"\n')
    original = config.read_bytes()

    with pytest.raises(KitError, match=r"docs\.yaml"):
        mcp_service.install(project, CodexAdapter(), name="docs")
    assert config.read_bytes() == original


def test_duplicate_server_name_is_reported(mcp_service: MCPService, catalog: Path) -> None:
    source = catalog / "mcp/browser.yaml"
    (source.parent / "duplicate.yaml").write_bytes(source.read_bytes())
    with pytest.raises(KitError, match="Duplicate MCP server name"):
        mcp_service.catalog.servers()


@pytest.mark.parametrize(
    "name,url",
    [
        ("docs", "https://example.com"),
        ("instance", "not-a-url"),
        ("instance", "https://user:password@example.com/mcp"),
    ],
)
def test_invalid_endpoint_selection_writes_nothing(
    mcp_service: MCPService, project: Path, name: str, url: str
) -> None:
    with pytest.raises(KitError):
        mcp_service.install(project, CodexAdapter(), name=name, url=url)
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
    definition = {"name": "docs", "description": "Documentation", **connection}
    (catalog / "mcp/docs.yaml").write_text(yaml.safe_dump(definition), encoding="utf-8")

    with pytest.raises(KitError, match=error):
        mcp_service.install(project, CodexAdapter(), name="docs")

    assert list(project.iterdir()) == []
