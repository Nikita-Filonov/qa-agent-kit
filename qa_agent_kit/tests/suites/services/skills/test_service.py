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
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.skills import service
from qa_agent_kit.services.skills.catalog import SKILLS
from qa_agent_kit.services.skills.service import SkillsService


def test_install_language_and_repeat(
    skills_service: SkillsService,
    project: Path,
    adapter: AgentAdapter,
) -> None:
    (project / "AGENTS.md").write_text("Existing rules")

    first = skills_service.install(project, adapter.skills_directory, groups=Language.GO.groups)
    assert {item.skill.name for item in first} == {*SKILLS[Language.BASE], *SKILLS[Language.GO]}
    assert all(item.status is WriteStatus.CREATED for item in first)
    assert (
        project / adapter.skills_directory / "go-write-api-tests/references/details.md"
    ).read_text() == "Useful details"
    assert (project / "AGENTS.md").read_text() == "Existing rules"
    assert not (project / adapter.mcp_path).exists()

    repeated = skills_service.install(project, adapter.skills_directory, groups=Language.GO.groups)
    assert all(item.status is WriteStatus.UNCHANGED for item in repeated)


def test_default_bundle(skills_service: SkillsService, project: Path) -> None:
    installed = skills_service.install(project, CodexAdapter.skills_directory)

    assert [item.skill.name for item in installed] == [
        *SKILLS[Language.BASE],
        *SKILLS[Language.PYTHON],
    ]


def test_explicit_names_follow_catalog_order(skills_service: SkillsService) -> None:
    names = [
        SkillName.PYTHON_WRITE_API_TESTS,
        SkillName.GO_WRITE_API_TESTS,
        SkillName.GO_WRITE_API_TESTS,
    ]
    selected = skills_service.list_skills(names=names)

    assert [skill.name for skill in selected] == [
        SkillName.GO_WRITE_API_TESTS,
        SkillName.PYTHON_WRITE_API_TESTS,
    ]


def test_list_includes_all_registered_skills(skills_service: SkillsService) -> None:
    assert [item.name for item in skills_service.list_skills()] == list(SkillName)


def test_dry_run_writes_nothing(skills_service: SkillsService, project: Path) -> None:
    skills_service.install(project, CodexAdapter.skills_directory, dry_run=True)
    assert list(project.iterdir()) == []


def test_conflict_prevents_partial_install(skills_service: SkillsService, project: Path) -> None:
    destination = project / ".agents/skills/python-write-api-tests"
    destination.mkdir(parents=True)
    (destination / "SKILL.md").write_text("Local edits")
    with pytest.raises(KitError, match="differs"):
        skills_service.install(project, CodexAdapter.skills_directory)
    assert not (destination.parent / "qa-review-tests").exists()
    assert (destination / "SKILL.md").read_text() == "Local edits"


def test_failed_copy_rolls_back_created_skills(
    skills_service: SkillsService,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:

    def fail_during_install(
        destination: Path, files: dict[Path, bytes], *, rollback: ExitStack
    ) -> None:
        write_directory(destination, files, rollback=rollback)
        if destination.name == "python-write-api-tests":
            raise OSError("Disk full")

    monkeypatch.setattr(service, "write_directory", fail_during_install)
    with pytest.raises(OSError, match="Disk full"):
        skills_service.install(project, CodexAdapter.skills_directory)
    assert list((project / ".agents/skills").iterdir()) == []


def test_source_symlink_is_rejected(
    skills_service: SkillsService, project: Path, catalog: Path
) -> None:
    source = catalog / "skills/base/qa-review-tests"
    (source / "linked.md").symlink_to(source / "SKILL.md")
    with pytest.raises(KitError, match="symbolic links"):
        skills_service.install(project, CodexAdapter.skills_directory)
    assert list(project.iterdir()) == []


def test_empty_catalog_reports_missing_skills(tmp_path: Path) -> None:
    (tmp_path / "skills").mkdir()

    with pytest.raises(KitError, match="Missing or linked skill entry"):
        SkillsService(tmp_path).list_skills()


def test_unregistered_duplicate_does_not_change_catalog(
    skills_service: SkillsService, catalog: Path, project: Path
) -> None:
    duplicate = catalog / "skills/go/qa-review-tests"
    shutil.copytree(catalog / "skills/base/qa-review-tests", duplicate)

    selected = skills_service.list_skills()
    assert len(selected) == len(SkillName)
    assert [s.language for s in selected if s.name == "qa-review-tests"] == [Language.BASE]
    assert list(project.iterdir()) == []


def test_listing_skills_does_not_read_project_metadata(catalog: Path) -> None:
    (catalog / "pyproject.toml").write_text("incomplete edit")
    assert len(SkillsService(catalog).list_skills()) == len(SkillName)


@pytest.mark.parametrize("generated", ["__pycache__/client.pyc", "node_modules/lib/index.js"])
def test_generated_files_do_not_affect_reinstallation(
    skills_service: SkillsService, project: Path, generated: str
) -> None:
    directory = CodexAdapter.skills_directory
    names = [SkillName.PYTHON_WRITE_API_TESTS]
    [installed] = skills_service.install(project, directory, names=names)
    cache = installed.destination / "examples" / generated
    cache.parent.mkdir(parents=True)
    cache.write_text("generated")

    [repeated] = skills_service.install(project, directory, names=names)
    assert repeated.status == WriteStatus.UNCHANGED
    assert cache.read_text() == "generated"

    (installed.destination / "SKILL.md").write_text("Local edits")
    with pytest.raises(KitError, match="differs"):
        skills_service.install(project, directory, names=names)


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
        skills_service.install(
            project, CodexAdapter.skills_directory, names=[SkillName.QA_REVIEW_TESTS]
        )

    directory = project / ".agents/skills/qa-review-tests"
    assert (directory / "SKILL.md").read_text() == "User edit"
    assert (directory / "notes.md").read_text() == "User notes"
    assert not (directory / "references").exists()


def test_only_selected_skills_are_loaded(
    catalog: Path, skills_service: SkillsService, project: Path
) -> None:
    (catalog / "skills/base/qa-debug-tests/SKILL.md").unlink()
    with pytest.raises(KitError, match="qa-debug-tests"):
        skills_service.install(project, CodexAdapter.skills_directory)
    assert not list(project.iterdir())

    name = SkillName.GO_WRITE_API_TESTS
    [installed] = skills_service.install(project, CodexAdapter.skills_directory, names=[name, name])
    assert installed.skill.name is name


@pytest.mark.parametrize("dry_run", [False, True], ids=["install", "dry-run"])
def test_missing_manifest_preserves_user_edits_and_blocks_the_bundle(
    skills_service: SkillsService, catalog: Path, project: Path, dry_run: bool
) -> None:
    manifest = catalog / "skills/python/python-write-ui-tests/skill.yaml"
    manifest.unlink()
    directory = project / CodexAdapter.skills_directory
    edited = directory / "python-write-ui-tests" / "SKILL.md"
    edited.parent.mkdir(parents=True)
    edited.write_bytes(b"User edits")

    with pytest.raises(KitError, match="Missing skill manifest") as error:
        skills_service.install(project, CodexAdapter.skills_directory, dry_run=dry_run)

    assert str(manifest) in str(error.value)
    assert list(directory.iterdir()) == [edited.parent]
    assert list(edited.parent.iterdir()) == [edited]
    assert edited.read_bytes() == b"User edits"


@pytest.mark.parametrize("relative", [Path("."), Path("../outside"), Path("skills/../other")])
def test_unsafe_skills_directory_is_rejected(
    skills_service: SkillsService, project: Path, relative: Path
) -> None:
    with pytest.raises(KitError, match="Invalid file path"):
        skills_service.install(project, relative)

    assert not list(project.iterdir())
    assert not (project.parent / "outside").exists()
