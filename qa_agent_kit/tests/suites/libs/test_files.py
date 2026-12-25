import os
import stat
from contextlib import ExitStack
from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.directories import write_directory
from qa_agent_kit.libs.files.files import FileUpdate, read_file
from qa_agent_kit.tests.files import directory_files


def test_replacement_failure_preserves_original(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b"original")

    def fail(*args: object) -> None:
        raise OSError("Disk error")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError, match="Disk error"):
        FileUpdate(path, b"updated", b"original").apply()
    assert path.read_bytes() == b"original"
    assert list(tmp_path.iterdir()) == [path]


def test_changed_file_is_preserved(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_bytes(b"new user edit")
    with pytest.raises(KitError, match="File changed"):
        FileUpdate(path, b"our update", b"old version").apply()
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
        FileUpdate(link, b"updated", b"existing config").apply()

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
        FileUpdate(path, b"our config", previous=None).apply()

    assert path.read_bytes() == b"created by another process"
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.skipif(os.name == "nt", reason="POSIX file permissions")
def test_replacement_preserves_permissions(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b"original")
    path.chmod(0o640)
    FileUpdate(path, b"updated", b"original").apply()
    assert path.read_bytes() == b"updated"
    assert stat.S_IMODE(path.stat().st_mode) == 0o640


def test_write_directory_requires_paths_inside_destination(tmp_path: Path) -> None:
    destination = tmp_path / "skill"
    outside = tmp_path / "outside"
    for path in (outside, Path("../outside"), Path(".")):
        with pytest.raises(KitError, match="Invalid file path"):
            write_directory(destination, {path: b"invalid"}, rollback=ExitStack())

    assert not outside.exists()
    assert not destination.exists()


def test_directory_files_preserves_every_regular_file(tmp_path: Path) -> None:
    files = {
        Path("__pycache__/sample.pyc"): b"binary",
        Path("node_modules/sample/index.js"): b"source",
        Path("README.md"): b"guide",
    }
    with ExitStack() as rollback:
        write_directory(tmp_path / "new", files, rollback=rollback)
        assert directory_files(tmp_path / "new") == files


def test_failed_skill_write_cleans_up_staged_and_installed_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    destination = tmp_path / "skill"
    files = {Path("SKILL.md"): b"guide", Path("references/info.md"): b"info"}
    link = os.link

    def fail_second(source: Path, target: Path) -> None:
        if target.name == "info.md":
            assert source.read_bytes() == b"info"
            assert not target.exists()
            raise OSError("Disk full")
        link(source, target)

    monkeypatch.setattr(os, "link", fail_second)
    with pytest.raises(OSError, match="Disk full"), ExitStack() as rollback:
        write_directory(destination, files, rollback=rollback)
    assert not destination.exists()


def test_read_file_rejects_directories(tmp_path: Path) -> None:
    with pytest.raises(KitError, match="Expected a regular file"):
        read_file(tmp_path)


def test_concurrent_replacements_cannot_both_report_success(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "config.json"
    path.write_bytes(b"original")
    replace = os.replace

    def compete_before_replace(source: Path, destination: Path) -> None:
        monkeypatch.setattr(os, "replace", replace)
        with pytest.raises(KitError, match="in progress"):
            FileUpdate(path, b"second update", previous=b"original").apply()
        replace(source, destination)

    monkeypatch.setattr(os, "replace", compete_before_replace)
    FileUpdate(path, b"first update", previous=b"original").apply()

    assert path.read_bytes() == b"first update"
    assert list(tmp_path.iterdir()) == [path]
    FileUpdate(path, b"second update", previous=b"first update").apply()
    assert path.read_bytes() == b"second update"


def test_unchanged_plan_still_detects_concurrent_edits(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_bytes(b"original")
    update = FileUpdate(path, content=b"original", previous=read_file(path))
    path.write_bytes(b"user change")

    with pytest.raises(KitError, match="File changed"):
        update.apply()

    assert path.read_bytes() == b"user change"
