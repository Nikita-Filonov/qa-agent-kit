from collections.abc import Iterator
from pathlib import Path

from pydantic import ValidationError

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.libs.yaml.loader import load_yaml
from qa_agent_kit.services.skills.schema import SkillFileSchema, SkillManifestSchema

MANIFEST = "skill.yaml"


def load_manifest(directory: Path) -> SkillManifestSchema:
    validate_directory(directory)
    path = directory / MANIFEST

    if path.is_symlink():
        raise KitError(f"Skills cannot contain symbolic links: {path}")

    if not path.is_file():
        raise KitError(f"Missing skill manifest: {path}")

    try:
        return SkillManifestSchema.model_validate(load_yaml(path))
    except (ValidationError, OSError) as error:
        raise KitError(f"Invalid skill manifest {path}: {error}") from error


def manifest_files(manifest: SkillManifestSchema) -> Iterator[SkillFileSchema]:
    for folder, entries in (("standards", manifest.standards), ("examples", manifest.examples)):
        for entry in entries:
            path = Path(folder) / entry
            yield SkillFileSchema(source=path, target=path)

    yield from manifest.files
