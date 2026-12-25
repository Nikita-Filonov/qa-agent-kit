from collections.abc import Callable, Iterator
from contextlib import ExitStack
from pathlib import Path
from uuid import uuid4

import pytest

type CreateUpload = Callable[[bytes], Path]


@pytest.fixture(scope="session")
def upload_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("uploads")


@pytest.fixture
def create_upload(upload_store: Path) -> Iterator[CreateUpload]:
    with ExitStack() as cleanup:

        def create(content: bytes) -> Path:
            target = upload_store / uuid4().hex
            cleanup.callback(target.unlink, missing_ok=True)
            target.write_bytes(content)
            return target

        yield create


@pytest.mark.parametrize("content", [b"one", b"two"])
def test_delete_one_upload(upload_store: Path, create_upload: CreateUpload, content: bytes) -> None:
    assert not list(upload_store.iterdir()), "Previous test left uploads behind"
    selected = create_upload(content)
    neighbor = create_upload(content)

    selected.unlink()

    assert not selected.exists()
    assert neighbor.read_bytes() == content
