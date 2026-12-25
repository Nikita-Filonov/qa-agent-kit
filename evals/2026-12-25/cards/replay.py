"""Replay the saved suites on the original service and one faulty copy."""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
SUITES = ("control.py", "initial.py", "revised.py")
REJECTION = 'raise HTTPException(409, "past")'
RESET = 'store[key]["expiry"] = 7'


def run_suites(work: Path, service: str, *, faulty: bool) -> None:
    (work / "service.py").write_text(service, encoding="utf-8")
    report = work / "results.xml"
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "--junitxml", report, *SUITES],
        cwd=work,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode != int(faulty) or not report.exists():
        raise SystemExit(result.stdout + result.stderr)

    cases = ElementTree.parse(report).findall(".//testcase")
    failures = [case for case in cases if case.find("failure") is not None]
    if len(cases) != 20 or any(
        case.find("error") is not None or case.find("skipped") is not None for case in cases
    ):
        raise SystemExit(result.stdout)
    expected = ["revised.test_negative_expiry_returns_conflict_without_writing"] if faulty else []
    if [f"{case.get('classname')}.{case.get('name')}" for case in failures] != expected:
        raise SystemExit(result.stdout)
    if faulty:
        message = failures[0].findtext("failure", "")
        if "'expiry': 7" not in message or "'expiry': 14" not in message:
            raise SystemExit(result.stdout)
        print("Reset after 409 detected only by the revised suite (expected 14, observed 7).")
    else:
        print("All 20 tests passed on the original service.")


def main() -> None:
    original = (ROOT / "service.py").read_text(encoding="utf-8")
    if original.count(REJECTION) != 1:
        raise SystemExit("Expected a single rejection in service.py")
    faulty = original.replace(REJECTION, f"{RESET}\n            {REJECTION}")

    with TemporaryDirectory() as folder:
        work = Path(folder)
        for suite in SUITES:
            shutil.copyfile(ROOT / suite, work / suite)
        run_suites(work, original, faulty=False)
        run_suites(work, faulty, faulty=True)


if __name__ == "__main__":
    main()
