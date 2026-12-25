from pathlib import Path

import pytest
import yaml

from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.skills.catalog import SKILLS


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
    for language, names in SKILLS.items():
        for name in names:
            directory = root / "skills" / language / name
            directory.mkdir(parents=True)
            (directory / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: An example\n---\nInstructions"
            )
            (directory / "skill.yaml").write_text("{}\n")
            (directory / "references").mkdir()
            (directory / "references/details.md").write_text("Useful details")


def create_instructions(root: Path) -> None:
    languages = {
        "base": "# Project rules\nOwn test data.\n",
        "python": "## Python\nUse project fixtures.\n",
        "go": "## Go\nUse Axiom. Run go test.\n",
    }
    standards = root / "standards"
    standards.mkdir()
    for language, content in languages.items():
        path = root / "agents" / language / "AGENTS.md"
        path.parent.mkdir(parents=True)
        path.write_text(content)
        (path.parent / "agents.yaml").write_text(
            f"sections: [{{title: {language.title()} rules, standards: [{language}.md]}}]\n"
        )
        (standards / f"{language}.md").write_text(f"---\nrules: [Apply {language} rules.]\n---\n")


def create_mcp(root: Path) -> None:
    servers: dict[str, dict[str, object]] = {
        "playwright": {"description": "A local server", "command": "node", "args": ["server.js"]},
        "context7": {
            "description": "Documentation",
            "url": "https://example.com/mcp",
            "bearer_token_env": "DOCS_TOKEN",
        },
        "gitlab": {
            "description": "Your instance",
            "requires_url": True,
            "header_env": {"Authorization": "INSTANCE_TOKEN"},
        },
    }
    directory = root / "mcp"
    directory.mkdir(parents=True)
    for server in MCPServerName:
        name = server.value
        fields = servers.get(name, servers["context7"])
        (directory / f"{name}.yaml").write_text(yaml.safe_dump({"name": name, **fields}))
