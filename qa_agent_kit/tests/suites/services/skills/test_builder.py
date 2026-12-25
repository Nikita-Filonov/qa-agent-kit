import os
from pathlib import Path

import pytest

from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.skills.model import Skill
from qa_agent_kit.services.skills.builder import SkillBuilder
from qa_agent_kit.services.skills.service import SkillsService
from qa_agent_kit.tests.files import directory_files


def test_build_combines_local_shared_and_custom_files(catalog: Path, skill: Skill) -> None:
    local = directory_files(skill.directory)
    del local[Path("skill.yaml")]

    shared = catalog / "standards/base"
    shared.mkdir(parents=True)
    (shared / "design.md").write_text("# Design")
    (shared / "draft.md").write_text("# Draft")

    example = catalog / "examples/python/tests"
    example.mkdir(parents=True)
    (example / "test_profile.py").write_text("assert True")

    templates = catalog / "templates"
    templates.mkdir()
    (templates / "asset.bin").write_bytes(b"\x00\xff")

    (skill.directory / "skill.yaml").write_text(
        "standards: [base/design.md, base/design.md]\n"
        "examples: [python, python/tests]\n"
        "files:\n  - source: templates\n    target: assets\n"
    )

    builder = SkillBuilder(catalog)
    result = builder.build(skill)

    assert result == {
        **local,
        Path("standards/base/design.md"): b"# Design",
        Path("examples/python/tests/test_profile.py"): b"assert True",
        Path("assets/asset.bin"): b"\x00\xff",
    }
    assert list(builder.build(skill).items()) == list(result.items())
    assert not (skill.directory / "standards").exists()


def test_skip_generated_and_private_files(catalog: Path, skill: Skill) -> None:
    example = catalog / "examples/demo"
    example.mkdir(parents=True)
    (example / "test.py").write_text("pass")
    for name in (
        ".venv/bin/python",
        "__pycache__/main.pyc",
        ".env.local",
        "target/app",
        ".git/config",
        "test-results/trace.zip",
        "allure-results/result.json",
        "secret.key",
    ):
        path = example / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("private")
    (skill.directory / "skill.yaml").write_text("examples: [demo]")

    files = SkillBuilder(catalog).build(skill)
    assert [p.name for p in files if p.parts[0] == "examples"] == ["test.py"]


@pytest.mark.parametrize(
    "manifest",
    [
        "files: [{source: text, target: SKILL.md}]",
        "files: [{source: skills/python/python-write-api-tests/skill.yaml, target: assets/copy}]",
        "files: [{source: text, target: skill.yaml}]",
        "files: [{source: text, target: references/details.md}]",
        "files: [{source: text, target: references/details.md/file}]",
        "files: [{source: text, target: REFERENCES/DETAILS.md}]",
        "files: [{source: .env, target: data}]",
        "files: [{source: text, target: .env}]",
    ],
)
def test_conflict_prevents_writes(
    catalog: Path, skill: Skill, manifest: str, skills_service: SkillsService, project: Path
) -> None:
    (catalog / "text").write_text("Useful details")
    (catalog / ".env").write_text("private")
    (skill.directory / "skill.yaml").write_text(manifest)
    with pytest.raises(KitError, match=skill.name):
        skills_service.install(project, CodexAdapter.skills_directory)
    assert list(project.iterdir()) == []


@pytest.mark.parametrize("entry", ["alias/page.md", "alias", "demo"])
def test_symlink_in_shared_path_is_rejected(catalog: Path, skill: Skill, entry: str) -> None:
    folder = catalog / "standards/demo"
    folder.mkdir(parents=True)
    (folder / "page.md").write_text("content")
    (folder / "link").symlink_to(folder / "page.md")
    (folder.parent / "alias").symlink_to(folder, target_is_directory=True)
    (skill.directory / "skill.yaml").write_text(f"standards: [{entry}]")
    with pytest.raises(KitError, match="symbolic link"):
        SkillBuilder(catalog).build(skill)


def test_missing_source_names_skill_and_manifest(catalog: Path, skill: Skill) -> None:
    (skill.directory / "skill.yaml").write_text("standards: [python/ui/missing.md]")
    with pytest.raises(KitError) as failure:
        SkillBuilder(catalog).build(skill)

    assert skill.name in str(failure.value)
    assert "missing.md" in str(failure.value)
    assert "skill.yaml" in str(failure.value)


def test_install_compares_compiled_files(
    catalog: Path, skill: Skill, skills_service: SkillsService, project: Path
) -> None:
    (catalog / "file.txt").write_text("example")
    (skill.directory / "skill.yaml").write_text("files: [{source: file.txt, target: assets/a}]")
    adapter = CodexAdapter()
    [planned] = skills_service.install(
        project, adapter.skills_directory, names=[skill.name], dry_run=True
    )
    assert not planned.destination.exists()
    expected = directory_files(skill.directory)
    del expected[Path("skill.yaml")]
    expected[Path("assets/a")] = b"example"

    [installed] = skills_service.install(project, adapter.skills_directory, names=[skill.name])
    assert directory_files(installed.destination) == expected
    [repeated] = skills_service.install(project, adapter.skills_directory, names=[skill.name])
    assert repeated.status == WriteStatus.UNCHANGED

    (catalog / "file.txt").write_text("changed")
    with pytest.raises(KitError, match="differs"):
        skills_service.install(project, adapter.skills_directory, names=[skill.name])
    assert (installed.destination / "assets/a").read_bytes() == b"example"


def test_redistributable_env_template_is_preserved(catalog: Path, skill: Skill) -> None:
    (skill.directory / ".env.example").write_text("API_KEY=")
    (skill.directory / ".env.local").write_text("private")

    files = SkillBuilder(catalog).build(skill)

    assert files[Path(".env.example")] == b"API_KEY="
    assert Path(".env.local") not in files


def test_copy_preserves_markdown_without_following_links(catalog: Path, skill: Skill) -> None:
    standards = catalog / "standards"
    guide = b"# Guide\r\n\r\n[More](other.md#details)\r\n"
    (standards / "guide.md").write_bytes(guide)
    (standards / "other.md").write_text("# Details")
    (skill.directory / "skill.yaml").write_text(
        "standards: [guide.md]\n"
        "files: [{source: standards/guide.md, target: references/renamed.md}]\n"
    )

    files = SkillBuilder(catalog).build(skill)

    assert files[Path("standards/guide.md")] == guide
    assert files[Path("references/renamed.md")] == guide
    assert Path("standards/other.md") not in files


def test_missing_entry_after_selection_is_reported(catalog: Path, skill: Skill) -> None:
    (skill.directory / "SKILL.md").unlink()
    with pytest.raises(KitError, match="Missing SKILL.md"):
        SkillBuilder(catalog).build(skill)


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX named pipes")
def test_special_files_cannot_be_bundled(catalog: Path, skill: Skill) -> None:
    os.mkfifo(skill.directory / "pipe")
    with pytest.raises(KitError, match="regular file"):
        SkillBuilder(catalog).build(skill)
