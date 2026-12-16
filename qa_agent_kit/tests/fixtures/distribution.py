import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class InstalledPackage:
    cli: Path
    resources: Path


def _run(args: list[str], cwd: Path) -> str:
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout.strip()


@pytest.fixture(scope="session")
def distributions(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    destination = tmp_path_factory.mktemp("distributions").resolve()
    _run(
        [
            "uv",
            "build",
            "--no-sources",
            "--python",
            sys.executable,
            "--out-dir",
            str(destination),
            str(ROOT),
        ],
        cwd=destination,
    )
    return {
        "wheel": next(destination.glob("*.whl")),
        "sdist": next(destination.glob("*.tar.gz")),
    }


@pytest.fixture(scope="session", params=["wheel", "sdist"])
def installed_package(
    request: pytest.FixtureRequest,
    distributions: dict[str, Path],
    tmp_path_factory: pytest.TempPathFactory,
) -> InstalledPackage:
    directory = tmp_path_factory.mktemp(request.param).resolve()
    environment = directory / ".venv"
    scripts = environment / ("Scripts" if os.name == "nt" else "bin")
    python = scripts / ("python.exe" if os.name == "nt" else "python")
    cli = scripts / ("qa-agent-kit.exe" if os.name == "nt" else "qa-agent-kit")

    _run(["uv", "venv", "--python", sys.executable, str(environment)], cwd=directory)
    _run(
        ["uv", "pip", "install", "--python", str(python), str(distributions[request.param])],
        cwd=directory,
    )
    content = _run(
        [
            str(python),
            "-I",
            "-c",
            "from qa_agent_kit.config import CONTENT_ROOT; print(CONTENT_ROOT)",
        ],
        cwd=directory,
    )
    resources = Path(content)
    assert resources.is_relative_to(environment)
    assert resources.name == "resources"
    return InstalledPackage(cli=cli, resources=resources)
