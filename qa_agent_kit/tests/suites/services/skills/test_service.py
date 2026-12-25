import shutil
from contextlib import ExitStack
from pathlib import Path

import pytest

from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.directories import write_directory
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.skills.names import SkillName, SkillSelection
from qa_agent_kit.services.skills import service
from qa_agent_kit.services.skills.catalog import SKILLS
from qa_agent_kit.services.skills.service import SkillsService


def test_install_language_and_repeat(
    skills_service: SkillsService,
    project: Path,
    adapter: AgentAdapter,
) -> None:
    (project / "AGENTS.md").write_text("Existing rules")
    first = skills_service.install(project, adapter, language=Language.GO)
    assert {item.skill.name for item in first} == {*SKILLS[Language.BASE], *SKILLS[Language.GO]}
    assert all(item.status is WriteStatus.CREATED for item in first)
    assert (
        project / adapter.skills_directory / "go-write-api-tests/references/details.md"
    ).read_text() == "Useful details"
    assert (project / "AGENTS.md").read_text() == "Existing rules"
    assert not (project / adapter.mcp_path).exists()
    repeated = skills_service.install(project, adapter, language=Language.GO)
    assert all(item.status is WriteStatus.UNCHANGED for item in repeated)


def test_default_and_individual_selection(skills_service: SkillsService) -> None:
    assert {s.name for s in skills_service.catalog.select()} == {
        *SKILLS[Language.BASE],
        *SKILLS[Language.PYTHON],
    }
    assert [
        s.name for s in skills_service.catalog.select(names=[SkillName.GO_WRITE_API_TESTS])
    ] == ["go-write-api-tests"]
    assert len(skills_service.catalog.select(language=SkillSelection.ALL)) == len(SkillName)


def test_dry_run_writes_nothing(skills_service: SkillsService, project: Path) -> None:
    skills_service.install(project, CodexAdapter(), dry_run=True)
    assert list(project.iterdir()) == []


def test_conflict_prevents_partial_install(skills_service: SkillsService, project: Path) -> None:
    destination = project / ".agents/skills/python-write-api-tests"
    destination.mkdir(parents=True)
    (destination / "SKILL.md").write_text("Local edits")
    with pytest.raises(KitError, match="differs"):
        skills_service.install(project, CodexAdapter())
    assert not (destination.parent / "qa-review-tests").exists()
    assert (destination / "SKILL.md").read_text() == "Local edits"


def test_failed_copy_rolls_back_created_skills(
    skills_service: SkillsService,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:

    def fail_second(destination: Path, files: dict[Path, bytes], *, rollback: ExitStack) -> None:
        write_directory(destination, files, rollback=rollback)
        if destination.name == "python-write-api-tests":
            raise OSError("Disk full")

    monkeypatch.setattr(service, "write_directory", fail_second)
    with pytest.raises(OSError, match="Disk full"):
        skills_service.install(project, CodexAdapter())
    assert list((project / ".agents/skills").iterdir()) == []


def test_source_symlink_is_rejected(
    skills_service: SkillsService, project: Path, catalog: Path
) -> None:
    source = catalog / "skills/base/qa-review-tests"
    (source / "linked.md").symlink_to(source / "SKILL.md")
    with pytest.raises(KitError, match="symbolic links"):
        skills_service.install(project, CodexAdapter())
    assert list(project.iterdir()) == []


def test_empty_catalog_reports_missing_skills(tmp_path: Path) -> None:
    (tmp_path / "skills").mkdir()

    with pytest.raises(KitError, match="Missing or linked skill entry"):
        SkillsService(tmp_path).catalog.select(SkillSelection.ALL)


def test_unregistered_duplicate_does_not_change_catalog(
    skills_service: SkillsService, catalog: Path, project: Path
) -> None:
    duplicate = catalog / "skills/go/qa-review-tests"
    shutil.copytree(catalog / "skills/base/qa-review-tests", duplicate)

    selected = skills_service.catalog.select(SkillSelection.ALL)
    assert len(selected) == len(SkillName)
    assert [s.language for s in selected if s.name == "qa-review-tests"] == [Language.BASE]
    assert list(project.iterdir()) == []


def test_listing_skills_does_not_read_project_metadata(catalog: Path) -> None:
    (catalog / "pyproject.toml").write_text("incomplete edit")
    assert len(SkillsService(catalog).catalog.select(SkillSelection.ALL)) == len(SkillName)


@pytest.mark.parametrize("generated", ["__pycache__/client.pyc", "node_modules/lib/index.js"])
def test_generated_files_do_not_affect_reinstallation(
    skills_service: SkillsService, project: Path, generated: str
) -> None:
    adapter = CodexAdapter()
    [installed] = skills_service.install(project, adapter, names=[SkillName.PYTHON_WRITE_API_TESTS])
    cache = installed.destination / "examples" / generated
    cache.parent.mkdir(parents=True)
    cache.write_text("generated")

    [repeated] = skills_service.install(project, adapter, names=[SkillName.PYTHON_WRITE_API_TESTS])
    assert repeated.status == WriteStatus.UNCHANGED
    assert cache.read_text() == "generated"

    (installed.destination / "SKILL.md").write_text("Local edits")
    with pytest.raises(KitError, match="differs"):
        skills_service.install(project, adapter, names=[SkillName.PYTHON_WRITE_API_TESTS])


def test_failure_preserves_concurrent_edits_and_new_files(
    skills_service: SkillsService, project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:

    def fail_after_edit(
        destination: Path, files: dict[Path, bytes], *, rollback: ExitStack
    ) -> None:
        write_directory(destination, files, rollback=rollback)
        (destination / "SKILL.md").write_text("User edit")
        (destination / "notes.md").write_text("User notes")
        raise OSError("Disk full")

    monkeypatch.setattr(service, "write_directory", fail_after_edit)
    with pytest.raises(OSError, match="Disk full"):
        skills_service.install(project, CodexAdapter(), names=[SkillName.QA_REVIEW_TESTS])

    directory = project / ".agents/skills/qa-review-tests"
    assert (directory / "SKILL.md").read_text() == "User edit"
    assert (directory / "notes.md").read_text() == "User notes"
    assert not (directory / "references").exists()


def test_only_selected_skills_are_loaded(
    catalog: Path, skills_service: SkillsService, project: Path
) -> None:
    (catalog / "skills/base/qa-debug-tests/SKILL.md").unlink()
    with pytest.raises(KitError, match="qa-debug-tests"):
        skills_service.install(project, CodexAdapter())
    assert not list(project.iterdir())

    name = SkillName.GO_WRITE_API_TESTS
    [installed] = skills_service.install(project, CodexAdapter(), names=[name, name])
    assert installed.skill.name is name
