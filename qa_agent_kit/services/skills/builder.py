from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.models.skills.model import Skill
from qa_agent_kit.services.skills.manifest import MANIFEST, load_manifest, manifest_files
from qa_agent_kit.services.skills.schema import SkillFileSchema, SkillManifestSchema
from qa_agent_kit.services.skills.sources import is_excluded, source_files


@dataclass(frozen=True, kw_only=True)
class _SkillSource:
    source: Path
    target: Path


class SkillBuilder:
    def __init__(self, root: Path) -> None:
        self._root = root

    def build(self, skill: Skill) -> dict[Path, bytes]:
        manifest = load_manifest(skill.directory)
        try:
            sources = self._collect_sources(skill.directory, manifest)
            files = _index_sources(sources)

            _validate_collisions(files)
            return {target: files[target].read_bytes() for target in sorted(files)}
        except (KitError, OSError) as error:
            raise KitError(
                f"Failed to build '{skill.name}' ({skill.directory / MANIFEST}): {error}"
            ) from error

    def _collect_sources(
        self, directory: Path, manifest: SkillManifestSchema
    ) -> Iterator[_SkillSource]:
        for source in source_files(self._root, directory.relative_to(self._root)):
            if source != directory / MANIFEST:
                yield _SkillSource(source=source, target=source.relative_to(directory))

        for entry in manifest_files(manifest):
            yield from self._expand_source(entry)

    def _expand_source(self, entry: SkillFileSchema) -> Iterator[_SkillSource]:
        _validate_destination(entry.target)
        base = self._root / entry.source

        for source in source_files(self._root, entry.source):
            if source.name == MANIFEST and source.is_relative_to(self._root / "skills"):
                raise KitError(f"Cannot bundle the skill manifest: {source}")

            yield _SkillSource(source=source, target=entry.target / source.relative_to(base))


def _index_sources(sources: Iterable[_SkillSource]) -> dict[Path, Path]:
    by_target: dict[Path, Path] = {}
    for item in sources:
        previous = by_target.setdefault(item.target, item.source)
        if previous != item.source:
            raise KitError(f"Conflicting sources for {item.target}: {previous} and {item.source}")

    if Path("SKILL.md") not in by_target:
        raise KitError("Missing SKILL.md")
    return by_target


def _validate_destination(target: Path) -> None:
    if target.parts[0].casefold() in {"skill.md", MANIFEST}:
        raise KitError(f"Reserved skill path: {target}")

    if is_excluded(target):
        raise KitError(f"Excluded skill target: {target}")


def _validate_collisions(sources: dict[Path, Path]) -> None:
    files = {path.as_posix().casefold() for path in sources}
    if len(files) != len(sources):
        raise KitError("Skill paths differ only in case")

    for path in sources:
        for parent in path.parents:
            if parent.as_posix().casefold() in files:
                raise KitError(f"Skill path is both a file and a directory: {parent}")
