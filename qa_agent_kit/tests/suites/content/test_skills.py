from pathlib import Path

import pytest
from pydantic import AliasPath, BaseModel, Field

from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.libs.yaml.frontmatter import load_frontmatter
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.skills.manifest import load_manifest
from qa_agent_kit.services.skills.service import SkillInstallation, SkillsService
from qa_agent_kit.tests.markdown import REPOSITORY, assert_local_links, markdown_links


class SkillMetadataSchema(BaseModel):
    name: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=64)
    description: str = Field(min_length=1, max_length=1024)
    language: Language = Field(validation_alias=AliasPath("metadata", "language"))


@pytest.fixture(scope="module", params=list(SkillName))
def installed_skill(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> SkillInstallation:
    name: SkillName = request.param
    project = tmp_path_factory.mktemp(name.value)
    service = SkillsService(REPOSITORY)

    [installed] = service.install(project, CodexAdapter.skills_directory, names=[name])
    assert installed.skill.name is name
    assert installed.status is WriteStatus.CREATED
    return installed


def test_skill_files(installed_skill: SkillInstallation) -> None:
    directory = installed_skill.destination

    assert (installed_skill.skill.directory / "skill.yaml").is_file()
    assert not (directory / "skill.yaml").exists()
    assert (directory / "LICENSE").is_file()
    assert (directory / "SKILL.md").is_file()


def test_skill_metadata(installed_skill: SkillInstallation) -> None:
    path = installed_skill.destination / "SKILL.md"
    metadata = SkillMetadataSchema.model_validate(load_frontmatter(path))

    assert metadata.name == installed_skill.skill.name, path
    assert metadata.language is installed_skill.skill.language, path


def test_skill_has_instructions_after_frontmatter(installed_skill: SkillInstallation) -> None:
    path = installed_skill.destination / "SKILL.md"
    document = path.read_text(encoding="utf-8")
    assert document.startswith("---\n"), path
    assert document.partition("\n---\n")[2].strip(), path


def test_skill_standards_match_manifest(installed_skill: SkillInstallation) -> None:
    manifest = load_manifest(installed_skill.skill.directory)
    workflow = installed_skill.destination / "SKILL.md"
    standards = {
        Path(link.path).relative_to("standards")
        for link in markdown_links(workflow)
        if link.path.startswith("standards/")
    }

    assert standards == set(manifest.standards), workflow


def test_installed_skill_links(installed_skill: SkillInstallation) -> None:
    directory = installed_skill.destination
    for page in directory.rglob("*.md"):
        assert_local_links(page, directory)
