"""Replay the reading queue tests against two independent changes in Chromium."""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent


def run_suite(suite: str, html: str, *, failures: int = 0, diagnostic: str = "") -> None:
    with TemporaryDirectory() as folder:
        work = Path(folder) / suite
        shutil.copytree(ROOT / suite, work)
        (work / "index.html").write_text(html, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--junitxml=results.xml"],
            cwd=work,
            capture_output=True,
            text=True,
            timeout=90,
        )
        report = work / "results.xml"
        if result.returncode != int(failures > 0) or not report.exists():
            raise SystemExit(result.stdout + result.stderr)

        cases = ElementTree.parse(report).findall(".//testcase")
        if len(cases) != 2 or any(
            case.find("error") is not None or case.find("skipped") is not None for case in cases
        ):
            raise SystemExit(result.stdout)
        messages = [
            case.findtext("failure", "") for case in cases if case.find("failure") is not None
        ]
        if len(messages) != failures or any(diagnostic not in message for message in messages):
            raise SystemExit(result.stdout)


def main() -> None:
    original = (ROOT / "index.html").read_text(encoding="utf-8")
    title = 'document.createElement("span")'
    if original.count(title) != 1 or original.count('"Try again"') != 1:
        raise SystemExit("Expected one title and one retry notice in index.html")
    restyled = original.replace(title, 'document.createElement("strong")')
    faulty = original.replace('"Try again"', '"Failed"')

    for suite in ("control", "initial", "revised"):
        run_suite(suite, original)
        run_suite(suite, faulty, failures=1, diagnostic="Actual value: Failed")
        run_suite(
            suite, restyled, failures=2 if suite == "initial" else 0, diagnostic='locator("span")'
        )
        print(f"{suite} passed the original and caught the wrong retry notice.")
    print("Only the initial Kit suite rejected the equivalent title markup.")


if __name__ == "__main__":
    main()
