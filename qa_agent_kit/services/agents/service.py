from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit import config
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.directories import project_directory
from qa_agent_kit.libs.files.files import FileUpdate, WriteStatus, read_file
from qa_agent_kit.models.agents import ProjectInstructions
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.services.agents.builder import AgentsBuilder

INSTRUCTIONS = "AGENTS.md"


@dataclass(frozen=True)
class InstructionsInstallation:
    path: Path
    status: WriteStatus


class AgentsService:
    def __init__(self, root: Path | None = None) -> None:
        root = root or config.CONTENT_ROOT
        self.directory = root / "agents"
        self.builder = AgentsBuilder(root)

    def list_languages(self) -> list[ProjectInstructions]:
        return [self._instructions(language) for language in Language]

    def init(
        self,
        project: Path,
        language: Language = DEFAULT_LANGUAGE,
        dry_run: bool = False,
    ) -> InstructionsInstallation:
        instructions = [self._instructions(group) for group in language.groups]
        content = self.builder.build(instructions)

        update = _prepare_update(project, content)
        status = update.apply(dry_run=dry_run)
        return InstructionsInstallation(path=update.path, status=status)

    def _instructions(self, language: Language) -> ProjectInstructions:
        path = self.directory / language / INSTRUCTIONS
        if not path.is_file():
            raise KitError(f"{language.title()} project instructions are missing: {path}")

        return ProjectInstructions(language=language, path=path)


def _prepare_update(project: Path, content: bytes) -> FileUpdate:
    path = project_directory(project) / INSTRUCTIONS
    previous = read_file(path)
    if previous is not None and previous != content:
        raise KitError(
            f"{path} already contains project instructions. Merge the language rules manually."
        )

    return FileUpdate(path=path, content=content, previous=previous)
