import shutil
from pathlib import Path

import pytest

from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.codex import CodexAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files import WriteStatus
from qa_agent_kit.services.skills.service import SkillsService


def test_install_language_and_repeat(
    skills_service: SkillsService,
    project: Path,
    adapter: AgentAdapter,
) -> None:
    (project / "AGENTS.md").write_text("Existing rules")
    first = skills_service.install(project, adapter, language="go")
    assert {item.skill.name for item in first} == {"qa-review", "go-api"}
    assert all(item.status is WriteStatus.CREATED for item in first)
    assert (
        project / adapter.skills_directory / "go-api/references/details.md"
    ).read_text() == "Useful details"
    assert (project / "AGENTS.md").read_text() == "Existing rules"
    assert not (project / adapter.mcp_path).exists()
    repeated = skills_service.install(project, adapter, language="go")
    assert all(item.status is WriteStatus.UNCHANGED for item in repeated)


def test_default_and_individual_selection(skills_service: SkillsService) -> None:
    assert {s.name for s in skills_service.select()} == {"qa-review", "python-api"}
    assert [s.name for s in skills_service.select(names=["go-api"])] == ["go-api"]
    assert len(skills_service.select(language="all")) == 3


def test_dry_run_writes_nothing(skills_service: SkillsService, project: Path) -> None:
    skills_service.install(project, CodexAdapter(), dry_run=True)
    assert list(project.iterdir()) == []


def test_conflict_prevents_partial_install(skills_service: SkillsService, project: Path) -> None:
    destination = project / ".agents/skills/python-api"
    destination.mkdir(parents=True)
    (destination / "SKILL.md").write_text("Local edits")
    with pytest.raises(KitError, match="differs"):
        skills_service.install(project, CodexAdapter())
    assert not (destination.parent / "qa-review").exists()
    assert (destination / "SKILL.md").read_text() == "Local edits"


def test_failed_copy_rolls_back_created_skills(
    skills_service: SkillsService,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real_copytree = shutil.copytree

    def fail_second(source, destination, *args, **kwargs):
        if Path(destination).name == "python-api":
            raise OSError("Disk full")
        return real_copytree(source, destination, *args, **kwargs)

    monkeypatch.setattr(shutil, "copytree", fail_second)
    with pytest.raises(OSError, match="Disk full"):
        skills_service.install(project, CodexAdapter())
    assert list((project / ".agents/skills").iterdir()) == []


def test_source_symlink_is_rejected(
    skills_service: SkillsService, project: Path, catalog: Path
) -> None:
    source = catalog / "skills/base/qa-review"
    (source / "linked.md").symlink_to(source / "SKILL.md")
    with pytest.raises(KitError, match="symbolic links"):
        skills_service.install(project, CodexAdapter())
    assert list(project.iterdir()) == []


def test_unknown_selection_is_actionable(skills_service: SkillsService) -> None:
    with pytest.raises(KitError, match="Unknown language"):
        skills_service.select(language="missing")
    with pytest.raises(KitError, match="Unknown skills"):
        skills_service.select(names=["missing"])


def test_empty_catalog_reports_missing_skills(tmp_path: Path) -> None:
    (tmp_path / "skills").mkdir()

    with pytest.raises(KitError, match="No skills found"):
        SkillsService(tmp_path).list_skills()


def test_duplicate_skill_names_prevent_installation(
    skills_service: SkillsService, catalog: Path, project: Path
) -> None:
    duplicate = catalog / "skills/go/qa-review"
    shutil.copytree(catalog / "skills/base/qa-review", duplicate)

    with pytest.raises(KitError, match="Skill names must be unique"):
        skills_service.install(project, CodexAdapter(), language="all")

    assert list(project.iterdir()) == []
