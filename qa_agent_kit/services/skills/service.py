import shutil
from pathlib import Path

from qa_agent_kit import config
from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files import WriteStatus, check_directory, directory_files, project_directory
from qa_agent_kit.services.skills.schema import SkillInstallationSchema, SkillSchema


class SkillsService:
    def __init__(self, root: Path | None = None) -> None:
        self.directory = (root or config.CONTENT_ROOT) / "skills"

    def list_skills(self) -> list[SkillSchema]:
        skills = [
            SkillSchema(
                name=path.parent.name, language=path.parent.parent.name, directory=path.parent
            )
            for path in sorted(self.directory.glob("*/*/SKILL.md"))
        ]
        if not skills:
            raise KitError(f"No skills found in {self.directory}")
        if len({skill.name for skill in skills}) != len(skills):
            raise KitError("Skill names must be unique across language groups.")

        return skills

    def select(self, language: str = "python", names: list[str] | None = None) -> list[SkillSchema]:
        skills = self.list_skills()
        if names:
            return self._select_names(skills, names)

        return self._select_language(skills, language)

    def plan(
        self,
        project: Path,
        adapter: AgentAdapter,
        language: str = "python",
        names: list[str] | None = None,
    ) -> list[SkillInstallationSchema]:
        skills = self.select(language, names)
        destination = project_directory(project) / adapter.skills_directory
        check_directory(destination)

        return [self._plan_skill(skill, destination / skill.name) for skill in skills]

    def install(
        self,
        project: Path,
        adapter: AgentAdapter,
        language: str = "python",
        names: list[str] | None = None,
        dry_run: bool = False,
    ) -> list[SkillInstallationSchema]:
        plan = self.plan(project, adapter, language, names)
        if not dry_run:
            self._copy_skills(plan)

        return plan

    @staticmethod
    def _select_names(skills: list[SkillSchema], names: list[str]) -> list[SkillSchema]:
        unknown = set(names) - {skill.name for skill in skills}
        if unknown:
            raise KitError(f"Unknown skills: {', '.join(sorted(unknown))}. Run 'skills list'.")

        return [skill for skill in skills if skill.name in names]

    @staticmethod
    def _select_language(skills: list[SkillSchema], language: str) -> list[SkillSchema]:
        groups = {skill.language for skill in skills}
        if language not in groups | {"all"}:
            raise KitError(
                f"Unknown language: {language}. Available: {', '.join(sorted(groups))}, all."
            )

        return [
            skill for skill in skills if language == "all" or skill.language in {"base", language}
        ]

    @staticmethod
    def _plan_skill(skill: SkillSchema, destination: Path) -> SkillInstallationSchema:
        source = directory_files(skill.directory)
        check_directory(destination)
        if not destination.exists():
            return SkillInstallationSchema(
                skill=skill, destination=destination, status=WriteStatus.CREATED
            )

        if directory_files(destination) != source:
            raise KitError(
                f"Existing skill differs: {destination}. Keep your edits and merge explicitly."
            )

        return SkillInstallationSchema(
            skill=skill, destination=destination, status=WriteStatus.UNCHANGED
        )

    @staticmethod
    def _copy_skills(plan: list[SkillInstallationSchema]) -> None:
        created: list[Path] = []
        try:
            for item in plan:
                if item.status is WriteStatus.UNCHANGED:
                    continue

                check_directory(item.destination)
                item.destination.parent.mkdir(parents=True, exist_ok=True)
                item.destination.mkdir()
                created.append(item.destination)
                shutil.copytree(item.skill.directory, item.destination, dirs_exist_ok=True)
        except (OSError, KitError):
            for directory in reversed(created):
                shutil.rmtree(directory)
            raise
