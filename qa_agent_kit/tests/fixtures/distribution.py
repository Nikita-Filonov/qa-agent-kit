import os
import subprocess
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
PRIVATE_FILES = (
    ".env",
    ".envrc",
    ".env.production",
    "private.pem",
    "private.PEM",
    "credentials.JSON",
    "CredenTials.JsOn",
    "SecretS.yaml",
    "secrets.YML",
    "tls.PfX",
    ".ENV.production",
    ".env.local.py",
    "id_ed25519",
    ".coverage-old",
)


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
    if release := os.environ.get("QA_KIT_DIST"):
        return _archives(Path(release).resolve())

    return build_distributions(ROOT, tmp_path_factory.mktemp("distributions").resolve())


def build_distributions(root: Path, destination: Path) -> dict[str, Path]:
    destination.mkdir(exist_ok=True)
    _run(
        [
            "uv",
            "build",
            "--no-sources",
            "--python",
            sys.executable,
            "--out-dir",
            str(destination),
            str(root),
        ],
        cwd=destination,
    )
    return _archives(destination)


def _archives(directory: Path) -> dict[str, Path]:
    [wheel] = directory.glob("*.whl")
    [sdist] = directory.glob("*.tar.gz")
    return {"wheel": wheel, "sdist": sdist}


@pytest.fixture(scope="session", params=["wheel", "sdist"])
def installed_package(
    request: pytest.FixtureRequest,
    distributions: dict[str, Path],
    tmp_path_factory: pytest.TempPathFactory,
) -> InstalledPackage:
    return install_package(
        distributions[request.param], tmp_path_factory.mktemp(request.param).resolve()
    )


def install_package(archive: Path, directory: Path) -> InstalledPackage:
    directory.mkdir(exist_ok=True)
    environment = directory / ".venv"
    scripts = environment / ("Scripts" if os.name == "nt" else "bin")
    python = scripts / ("python.exe" if os.name == "nt" else "python")
    cli = scripts / ("qa-agent-kit.exe" if os.name == "nt" else "qa-agent-kit")

    _run(["uv", "venv", "--python", sys.executable, str(environment)], cwd=directory)
    _run(
        ["uv", "pip", "install", "--python", str(python), str(archive)],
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


@pytest.fixture(scope="session")
def sample_source(distributions: dict[str, Path], tmp_path_factory: pytest.TempPathFactory) -> Path:
    tmp_path = tmp_path_factory.mktemp("sample").resolve()
    with tarfile.open(distributions["sdist"]) as archive:
        archive.extractall(tmp_path, filter="data")
        root = tmp_path / archive.getnames()[0].split("/", 1)[0]

    skill = root / "skills/python/python-write-api-tests"
    (skill / "SKILL.md").write_text("[Assertions](standards/base/principles/assertions.md)")
    (skill / "skill.yaml").write_text(
        "standards: [base/principles/assertions.md]\n"
        "examples:\n"
        "  - python/projects/chat/assertions\n"
        "  - python/concepts/builders/orders.py\n"
        "  - python/concepts/builders/test_order_builders.py\n"
        "  - python/concepts/schemas/profile.py\n"
        "  - python/concepts/schemas/test_patch.py\n"
        "files:\n"
        "  - source: examples/python/projects/chat/pytest.ini\n"
        "    target: assets/pytest.ini\n"
    )

    assertions = root / "examples/python/projects/chat/assertions"
    for name in PRIVATE_FILES:
        (assertions / name).write_text("exclude me")
    for private_directory in (
        ".ssh",
        ".venv",
        "target",
        "secrets",
        "nested/SeCrEtS",
        "nested/REPORTS",
        "nested/Build",
        "nested/DiSt",
        "nested/ArTiFaCtS",
        "nested/TaRgEt",
        "nested/VenV",
        "nested/HtmlCov",
        "nested/Allure-Results",
        "nested/Allure-Report",
        "nested/Playwright-Report",
        "nested/Test-Results",
        "nested/Node_Modules",
        "nested/__Pycache__",
        "node_modules",
    ):
        directory = assertions / private_directory
        directory.mkdir(parents=True)
        (directory / "private.py").write_text("exclude me")
    (root / "mcp/SecretS.yaml").write_text("exclude me")
    (assertions / ".env.example").write_text("EXAMPLE_TOKEN=")
    return root


@pytest.fixture(scope="session")
def sample_distributions(
    sample_source: Path, tmp_path_factory: pytest.TempPathFactory
) -> dict[str, Path]:
    return build_distributions(sample_source, tmp_path_factory.mktemp("sample-dist").resolve())
