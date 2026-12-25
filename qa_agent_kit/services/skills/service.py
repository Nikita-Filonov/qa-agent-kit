from collections.abc import Collection
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.directories import project_directory, write_directory
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.libs.files.paths import validate_directory, validate_relative_path
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.models.skills.model import Skill
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.skills.builder import SkillBuilder
from qa_agent_kit.services.skills.catalog import SKILLS, load_skill
from qa_agent_kit.services.skills.sources import read_skill_files


@dataclass(frozen=True)
class SkillInstallation:
    skill: Skill
    destination: Path
    status: WriteStatus


@dataclass(frozen=True)
class _SkillPlan:
    installation: SkillInstallation
    files: dict[Path, bytes]


class SkillsService:
    def __init__(self, root: Path) -> None:
        self._directory = root / "skills"
        self._builder = SkillBuilder(root)

    def list_skills(
        self,
        *,
        groups: Collection[Language] = tuple(Language),
        names: Collection[SkillName] = (),
    ) -> list[Skill]:
        skills = []
        for language, registered in SKILLS.items():
            if not names and language not in groups:
                continue

            for name in registered:
                if not names or name in names:
                    skills.append(load_skill(self._directory, language, name))

        return skills

    def install(
        self,
        project: Path,
        skills_directory: Path,
        *,
        groups: Collection[Language] = DEFAULT_LANGUAGE.groups,
        names: Collection[SkillName] = (),
        dry_run: bool = False,
    ) -> list[SkillInstallation]:
        validate_relative_path(skills_directory)
        directory = project_directory(project) / skills_directory
        skills = self.list_skills(groups=groups, names=names)

        plan = [self._plan_skill(skill, directory / skill.name) for skill in skills]
        if not dry_run:
            _apply_plan(plan)

        return [item.installation for item in plan]

    def _plan_skill(self, skill: Skill, destination: Path) -> _SkillPlan:
        validate_directory(destination)
        files = self._builder.build(skill)

        status = WriteStatus.CREATED
        if destination.exists():
            if read_skill_files(destination) != files:
                raise KitError(
                    f"Existing skill differs: {destination}. Keep your edits and merge explicitly."
                )
            status = WriteStatus.UNCHANGED

        result = SkillInstallation(skill=skill, destination=destination, status=status)
        return _SkillPlan(installation=result, files=files)


def _apply_plan(plan: list[_SkillPlan]) -> None:
    with ExitStack() as rollback:
        for item in plan:
            if item.installation.status is WriteStatus.CREATED:
                write_directory(item.installation.destination, item.files, rollback=rollback)

        rollback.pop_all()
