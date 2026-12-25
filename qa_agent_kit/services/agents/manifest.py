from pathlib import Path

from pydantic import ValidationError

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.libs.yaml.frontmatter import load_frontmatter
from qa_agent_kit.libs.yaml.loader import load_yaml
from qa_agent_kit.services.agents.schema import (
    AgentsManifestSchema,
    AgentsSectionSchema,
    StandardMetadataSchema,
)

MANIFEST = "agents.yaml"


def load_context(path: Path) -> str:
    _validate_source(path)
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise KitError(f"Project instructions are empty: {path}")

    return text


def load_sections(directory: Path) -> list[AgentsSectionSchema]:
    path = directory / MANIFEST
    _validate_source(path)
    if not path.is_file():
        raise KitError(f"Missing agents manifest: {path}")

    try:
        return AgentsManifestSchema.model_validate(load_yaml(path)).sections
    except (ValidationError, OSError) as error:
        raise KitError(f"Invalid agents manifest {path}: {error}") from error


def load_rules(path: Path) -> list[str]:
    _validate_source(path)
    if path.suffix != ".md" or not path.is_file():
        raise KitError(f"Expected a Markdown standard: {path}")

    try:
        return StandardMetadataSchema.model_validate(load_frontmatter(path)).rules
    except ValidationError as error:
        raise KitError(f"Invalid rules in {path}: {error}") from error


def _validate_source(path: Path) -> None:
    validate_directory(path.parent)
    if path.is_symlink():
        raise KitError(f"Project instructions cannot use symbolic links: {path}")
