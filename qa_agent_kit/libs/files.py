import os
import stat
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from qa_agent_kit.errors import KitError


class WriteStatus(StrEnum):
    CREATED = "created"
    UPDATED = "updated"
    UNCHANGED = "unchanged"


@dataclass(frozen=True)
class FileUpdate:
    path: Path
    content: bytes
    previous: bytes | None

    @property
    def status(self) -> WriteStatus:
        if self.previous == self.content:
            return WriteStatus.UNCHANGED
        if self.previous is None:
            return WriteStatus.CREATED
        return WriteStatus.UPDATED

    def apply(self, *, dry_run: bool = False) -> WriteStatus:
        if dry_run:
            return self.status
        return write_file(self.path, self.content, self.previous)


def check_directory(path: Path) -> None:
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise KitError(f"Use a real directory, not a symbolic link: {parent}")
        if parent.exists() and not parent.is_dir():
            raise KitError(f"Expected a directory: {parent}")


def project_directory(path: Path) -> Path:
    project = path.expanduser().absolute()
    check_directory(project)
    if not project.is_dir():
        raise KitError(f"Project directory does not exist: {project}")

    return project


def read_file(path: Path) -> bytes | None:
    check_directory(path.parent)
    if path.is_symlink():
        raise KitError(f"Refusing to replace a symbolic link: {path}")

    return path.read_bytes() if path.exists() else None


def write_file(path: Path, content: bytes, previous: bytes | None) -> WriteStatus:
    _check_unchanged(path, previous)
    if previous == content:
        return WriteStatus.UNCHANGED

    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if previous is not None else 0o600
    with _temporary_file(path, content, mode) as temporary:
        _check_unchanged(path, previous)
        if previous is None:
            os.link(temporary, path)  # Never replace a file created during installation.
        else:
            os.replace(temporary, path)

    return WriteStatus.CREATED if previous is None else WriteStatus.UPDATED


def _check_unchanged(path: Path, previous: bytes | None) -> None:
    if read_file(path) != previous:
        raise KitError(f"File changed while preparing installation: {path}. Run the command again.")


@contextmanager
def _temporary_file(path: Path, content: bytes, mode: int) -> Iterator[Path]:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(content)
            os.fchmod(output.fileno(), mode)
        yield temporary
    finally:
        temporary.unlink(missing_ok=True)


def directory_files(directory: Path) -> dict[Path, bytes]:
    check_directory(directory)
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise KitError(f"Skills cannot contain symbolic links: {path}")
        if path.is_file():
            result[path.relative_to(directory)] = path.read_bytes()

    return result
