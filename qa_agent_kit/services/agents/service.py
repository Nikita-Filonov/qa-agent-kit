from pathlib import Path

from qa_agent_kit import config
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files import FileUpdate, project_directory, read_file
from qa_agent_kit.services.agents.schema import InstructionsInstallationSchema, InstructionsSchema


class AgentsService:
    def __init__(self, root: Path | None = None) -> None:
        self.directory = (root or config.CONTENT_ROOT) / "agents"

    def list_languages(self) -> list[InstructionsSchema]:
        return [
            InstructionsSchema(language=path.parent.name, path=path)
            for path in sorted(self.directory.glob("*/AGENTS.md"))
        ]

    def init(
        self,
        project: Path,
        language: str = "python",
        dry_run: bool = False,
    ) -> InstructionsInstallationSchema:
        instructions = self._select_instructions(language)
        content = self._compose_instructions(instructions)
        update = self._prepare_update(project, content)

        status = update.apply(dry_run=dry_run)
        return InstructionsInstallationSchema(path=update.path, status=status)

    def _select_instructions(self, language: str) -> list[InstructionsSchema]:
        available = {item.language: item for item in self.list_languages()}
        if language not in available:
            raise KitError(f"Unknown language: {language}. Run 'agents list'.")
        if "base" not in available:
            raise KitError("Base project instructions are missing from the kit.")

        if language == "base":
            return [available["base"]]

        return [available["base"], available[language]]

    @staticmethod
    def _compose_instructions(instructions: list[InstructionsSchema]) -> bytes:
        sections = []
        for item in instructions:
            text = item.path.read_text(encoding="utf-8").strip()
            if not text:
                raise KitError(f"Project instructions are empty: {item.path}")
            sections.append(text)

        return ("\n\n".join(sections) + "\n").encode("utf-8")

    @staticmethod
    def _prepare_update(project: Path, content: bytes) -> FileUpdate:
        path = project_directory(project) / "AGENTS.md"
        previous = read_file(path)
        if previous is not None and previous != content:
            raise KitError(
                f"{path} already contains project instructions. Merge the language rules manually."
            )

        return FileUpdate(path=path, content=content, previous=previous)
