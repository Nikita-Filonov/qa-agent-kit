from collections.abc import Sequence
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit import config
from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.directories import project_directory, write_directory
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.models.skills.model import Skill
from qa_agent_kit.models.skills.names import SkillName, SkillSelection
from qa_agent_kit.services.skills.builder import SkillBuilder
from qa_agent_kit.services.skills.catalog import SkillCatalog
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
    def __init__(self, root: Path | None = None) -> None:
        root = root or config.CONTENT_ROOT
        self.catalog = SkillCatalog(root / "skills")
        self.builder = SkillBuilder(root)

    def install(
        self,
        project: Path,
        adapter: AgentAdapter,
        language: Language | SkillSelection = DEFAULT_LANGUAGE,
        names: Sequence[SkillName] = (),
        dry_run: bool = False,
    ) -> list[SkillInstallation]:
        skills = self.catalog.select(language, names)
        directory = project_directory(project) / adapter.skills_directory

        plan = [self._plan_skill(skill, directory / skill.name) for skill in skills]
        if not dry_run:
            _apply_plan(plan)

        return [item.installation for item in plan]

    def _plan_skill(self, skill: Skill, destination: Path) -> _SkillPlan:
        validate_directory(destination)
        files = self.builder.build(skill)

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
