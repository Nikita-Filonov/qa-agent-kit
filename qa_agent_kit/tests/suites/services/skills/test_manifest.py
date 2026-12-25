from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.services.skills.manifest import load_manifest
from qa_agent_kit.services.skills.schema import SkillFileSchema, SkillManifestSchema


def test_missing_manifest_identifies_its_path(tmp_path: Path) -> None:
    with pytest.raises(KitError, match="Missing skill manifest") as error:
        load_manifest(tmp_path)

    assert str(tmp_path / "skill.yaml") in str(error.value)


def test_explicit_manifest_without_dependencies(tmp_path: Path) -> None:
    (tmp_path / "skill.yaml").write_text("{}")
    assert load_manifest(tmp_path) == SkillManifestSchema()


def test_relative_paths_and_optional_sections(tmp_path: Path) -> None:
    (tmp_path / "skill.yaml").write_text(
        "standards: [base/architecture, python/ui/pages.md]\n"
        "files:\n  - source: templates/pytest.ini\n    target: assets/pytest.ini\n"
    )
    manifest = load_manifest(tmp_path)

    assert manifest.standards == [Path("base/architecture"), Path("python/ui/pages.md")]
    assert manifest.examples == []
    assert manifest.files == [
        SkillFileSchema(source=Path("templates/pytest.ini"), target=Path("assets/pytest.ini"))
    ]


@pytest.mark.parametrize(
    "document",
    [
        "standard: [base]",
        "examples: []\nexamples: []",
        "examples: python",
        "files: [{source: file.txt}]",
        "files: [{source: file.txt, target: a, extra: ignore}]",
        "files: [{source: file.txt, target: ../outside}]",
        "files: [{source: '../../passwd', target: passwd}]",
        "standards: ['/etc']",
        r"standards: ['C:\private']",
        "standards: ['C:relative']",
        "examples: ['.']",
        "examples: ['']",
        "examples: ['a/../b']",
        "examples: ['python/**']",
        "examples: [42]",
    ],
)
def test_invalid_manifest_identifies_its_source(tmp_path: Path, document: str) -> None:
    (tmp_path / "skill.yaml").write_text(document)
    with pytest.raises(KitError, match="skill.yaml"):
        load_manifest(tmp_path)


def test_linked_manifest_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "skill.yaml").symlink_to(tmp_path / "missing.yaml")
    with pytest.raises(KitError, match="symbolic link"):
        load_manifest(tmp_path)
