from pathlib import Path

import pytest
import yaml


@pytest.fixture
def project(tmp_path: Path) -> Path:
    path = tmp_path / "project"
    path.mkdir()
    return path


@pytest.fixture
def catalog(tmp_path: Path) -> Path:
    root = tmp_path / "catalog"
    create_skills(root)
    create_instructions(root)
    create_mcp(root)
    return root


def create_skills(root: Path) -> None:
    for language, name in [("base", "qa-review"), ("python", "python-api"), ("go", "go-api")]:
        directory = root / "skills" / language / name
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: An example\n---\nInstructions"
        )
        (directory / "references").mkdir()
        (directory / "references/details.md").write_text("Useful details")


def create_instructions(root: Path) -> None:
    languages = {
        "base": "# Project rules\nOwn test data.\n",
        "python": "## Python\nUse project fixtures.\n",
        "go": "## Go\nUse Axiom. Run go test.\n",
    }
    for language, content in languages.items():
        path = root / "agents" / language / "AGENTS.md"
        path.parent.mkdir(parents=True)
        path.write_text(content)


def create_mcp(root: Path) -> None:
    servers = {
        "browser": {"description": "A local server", "command": "node", "args": ["server.js"]},
        "docs": {
            "description": "Documentation",
            "url": "https://example.com/mcp",
            "bearer_token_env": "DOCS_TOKEN",
        },
        "instance": {
            "description": "Your instance",
            "requires_url": True,
            "header_env": {"Authorization": "INSTANCE_TOKEN"},
        },
    }
    directory = root / "mcp/servers"
    directory.mkdir(parents=True)
    for name, fields in servers.items():
        (directory / f"{name}.yaml").write_text(yaml.safe_dump({"name": name, **fields}))

    presets = root / "mcp/presets"
    presets.mkdir()
    (presets / "starter.yaml").write_text(
        "name: starter\ndescription: Browser and docs\nservers: [browser, docs]\n"
    )
