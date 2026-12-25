from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.languages import Language
from qa_agent_kit.services.agents.service import AgentsService


def test_composition_and_repeat(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project, language=Language.GO)

    assert result.status is WriteStatus.CREATED
    assert result.path.read_text() == (
        "# Project rules\nOwn test data.\n\n## Go\nUse Axiom. Run go test.\n\n"
        "## Base rules\n\n- Apply base rules.\n"
        "\n## Go rules\n\n- Apply go rules.\n"
    )
    assert agents_service.init(project, language=Language.GO).status is WriteStatus.UNCHANGED


def test_python_is_default(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project)
    assert result.path.read_text() == (
        "# Project rules\nOwn test data.\n\n## Python\nUse project fixtures.\n\n"
        "## Base rules\n\n- Apply base rules.\n"
        "\n## Python rules\n\n- Apply python rules.\n"
    )


def test_base_is_included_once(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project, language=Language.BASE)
    assert result.path.read_text() == (
        "# Project rules\nOwn test data.\n\n## Base rules\n\n- Apply base rules.\n"
    )


def test_init_preserves_existing_rules(agents_service: AgentsService, project: Path) -> None:
    (project / "AGENTS.md").write_text("My rules")
    with pytest.raises(KitError, match="already contains"):
        agents_service.init(project, language=Language.GO)
    assert (project / "AGENTS.md").read_text() == "My rules"


def test_dry_run_writes_nothing(agents_service: AgentsService, project: Path) -> None:
    result = agents_service.init(project, language=Language.GO, dry_run=True)
    assert result.status is WriteStatus.CREATED
    assert list(project.iterdir()) == []


def test_unregistered_language_does_not_change_catalog(
    agents_service: AgentsService, catalog: Path
) -> None:
    instructions = catalog / "agents/rust/AGENTS.md"
    instructions.parent.mkdir()
    instructions.write_text("## Rust\nRun cargo test.\n")

    assert {item.language for item in agents_service.list_languages()} == set(Language)


def test_missing_base_writes_nothing(
    agents_service: AgentsService, project: Path, catalog: Path
) -> None:
    (catalog / "agents/base/AGENTS.md").unlink()
    with pytest.raises(KitError, match="Base project instructions are missing"):
        agents_service.init(project, language=Language.GO)
    assert list(project.iterdir()) == []


def test_empty_language_writes_nothing(
    agents_service: AgentsService, project: Path, catalog: Path
) -> None:
    (catalog / "agents/go/AGENTS.md").write_text("\n")
    with pytest.raises(KitError, match="instructions are empty"):
        agents_service.init(project, language=Language.GO)
    assert list(project.iterdir()) == []


@pytest.mark.parametrize("dry_run", [False, True], ids=["install", "dry-run"])
def test_missing_manifest_preserves_existing_instructions(
    agents_service: AgentsService, catalog: Path, project: Path, dry_run: bool
) -> None:
    manifest = catalog / "agents/python/agents.yaml"
    manifest.unlink()
    instructions = project / "AGENTS.md"
    instructions.write_bytes(b"# User instructions\r\n")

    with pytest.raises(KitError, match="Missing agents manifest") as error:
        agents_service.init(project, dry_run=dry_run)

    assert str(manifest) in str(error.value)
    assert list(project.iterdir()) == [instructions]
    assert instructions.read_bytes() == b"# User instructions\r\n"
