import os
import stat
from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files import read_file, write_file


def test_replacement_failure_preserves_original(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b"original")

    def fail(*args):
        raise OSError("Disk error")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError, match="Disk error"):
        write_file(path, b"updated", b"original")
    assert path.read_bytes() == b"original"
    assert list(tmp_path.iterdir()) == [path]


def test_changed_file_is_preserved(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_bytes(b"new user edit")
    with pytest.raises(KitError, match="File changed"):
        write_file(path, b"our update", b"old version")
    assert path.read_bytes() == b"new user edit"


def test_symlinked_parent_is_rejected(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "linked"
    link.symlink_to(real, target_is_directory=True)
    with pytest.raises(KitError, match="symbolic link"):
        read_file(link / "config.json")
    assert list(real.iterdir()) == []


def test_symlinked_config_is_rejected(tmp_path: Path) -> None:
    original = tmp_path / "original.toml"
    original.write_bytes(b"existing config")
    link = tmp_path / "config.toml"
    try:
        link.symlink_to(original)
    except OSError as error:
        if getattr(error, "winerror", None) != 1314:
            raise
        pytest.skip("Windows requires permission to create symlinks")

    with pytest.raises(KitError, match="Refusing to replace a symbolic link"):
        write_file(link, b"updated", b"existing config")

    assert link.is_symlink()
    assert original.read_bytes() == b"existing config"


def test_concurrent_creation_preserves_new_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "config.toml"
    link = os.link

    def create_competing_config(source: Path, destination: Path) -> None:
        destination.write_bytes(b"created by another process")
        link(source, destination)

    monkeypatch.setattr(os, "link", create_competing_config)
    with pytest.raises(FileExistsError):
        write_file(path, b"our config", previous=None)

    assert path.read_bytes() == b"created by another process"
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.skipif(os.name == "nt", reason="POSIX file permissions")
def test_replacement_preserves_permissions(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b"original")
    path.chmod(0o640)
    write_file(path, b"updated", b"original")
    assert path.read_bytes() == b"updated"
    assert stat.S_IMODE(path.stat().st_mode) == 0o640
