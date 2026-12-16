from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files import WriteStatus
from qa_agent_kit.services.agents.service import AgentsService


def test_composition_and_repeat(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project, language="go")
    assert result.status is WriteStatus.CREATED
    assert result.path.read_text() == (
        "# Project rules\nOwn test data.\n\n## Go\nUse Axiom. Run go test.\n"
    )
    assert agents_service.init(project, language="go").status is WriteStatus.UNCHANGED


def test_python_is_default(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project)
    assert result.path.read_text() == (
        "# Project rules\nOwn test data.\n\n## Python\nUse project fixtures.\n"
    )


def test_base_is_included_once(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project, language="base")
    assert result.path.read_text() == "# Project rules\nOwn test data.\n"


def test_init_preserves_existing_rules(agents_service: AgentsService, project: Path) -> None:
    (project / "AGENTS.md").write_text("My rules")
    with pytest.raises(KitError, match="already contains"):
        agents_service.init(project, language="go")
    assert (project / "AGENTS.md").read_text() == "My rules"


def test_dry_run_and_unknown_language(agents_service: AgentsService, project: Path) -> None:
    agents_service.init(project, language="go", dry_run=True)
    with pytest.raises(KitError, match="Unknown language"):
        agents_service.init(project, language="../../README.md")
    assert list(project.iterdir()) == []


def test_new_language_needs_no_code_changes(
    agents_service: AgentsService, project: Path, catalog: Path
) -> None:
    instructions = catalog / "agents/rust/AGENTS.md"
    instructions.parent.mkdir()
    instructions.write_text("## Rust\nRun cargo test.\n")

    assert "rust" in {item.language for item in agents_service.list_languages()}
    result = agents_service.init(project, language="rust")
    assert result.path.read_text().endswith("\n\n## Rust\nRun cargo test.\n")
    assert result.path.read_text().startswith("# Project rules\n")


def test_missing_base_writes_nothing(
    agents_service: AgentsService, project: Path, catalog: Path
) -> None:
    (catalog / "agents/base/AGENTS.md").unlink()
    with pytest.raises(KitError, match="Base project instructions are missing"):
        agents_service.init(project, language="go")
    assert list(project.iterdir()) == []


def test_empty_language_writes_nothing(
    agents_service: AgentsService, project: Path, catalog: Path
) -> None:
    (catalog / "agents/go/AGENTS.md").write_text("\n")
    with pytest.raises(KitError, match="instructions are empty"):
        agents_service.init(project, language="go")
    assert list(project.iterdir()) == []
