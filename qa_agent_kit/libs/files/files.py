import os
import stat
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory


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
        status = self.status
        if dry_run:
            return status

        _validate_unchanged(self.path, self.previous)
        if status is not WriteStatus.UNCHANGED:
            _write_file(self)

        return status


def read_file(path: Path) -> bytes | None:
    validate_directory(path.parent)
    if path.is_symlink():
        raise KitError(f"Refusing to replace a symbolic link: {path}")

    if not path.exists():
        return None
    if not path.is_file():
        raise KitError(f"Expected a regular file: {path}")

    return path.read_bytes()


def _write_file(update: FileUpdate) -> None:
    path = update.path
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if update.previous is not None else 0o600

    with staged_file(path, update.content, mode) as temporary:
        if update.previous is None:
            _validate_unchanged(path, update.previous)
            os.link(temporary, path)
        else:
            _replace_unchanged(path, temporary, update.previous)


def _replace_unchanged(path: Path, temporary: Path, previous: bytes) -> None:
    # All kit processes must use the same lock across the final read and replacement.
    lock = path.with_name(f".{path.name}.qa-agent-kit.lock")
    try:
        lock.mkdir()
    except FileExistsError:
        raise KitError(
            f"Another update may be in progress for {path}. Retry after it finishes. "
            f"If no installer is running, check the lock directory: {lock}"
        ) from None

    try:
        _validate_unchanged(path, previous)
        os.replace(temporary, path)
    finally:
        lock.rmdir()


def _validate_unchanged(path: Path, previous: bytes | None) -> None:
    if read_file(path) != previous:
        raise KitError(f"File changed while preparing installation: {path}. Run the command again.")


@contextmanager
def staged_file(path: Path, content: bytes, mode: int = 0o600) -> Iterator[Path]:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(content)
        os.chmod(temporary, mode)
        yield temporary
    finally:
        temporary.unlink(missing_ok=True)
