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


@pytest.mark.skipif(os.name == "nt", reason="POSIX file permissions")
def test_replacement_preserves_permissions(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b"original")
    path.chmod(0o640)
    write_file(path, b"updated", b"original")
    assert path.read_bytes() == b"updated"
    assert stat.S_IMODE(path.stat().st_mode) == 0o640
