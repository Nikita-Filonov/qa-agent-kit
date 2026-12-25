"""Run each saved Axiom suite in its own copy of the spending limits module."""

import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def run_suite(suite: str, service: str, *diagnostics: str) -> None:
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for name in ("go.mod", "go.sum"):
            shutil.copyfile(ROOT / name, work / name)
        shutil.copytree(ROOT / suite, work / "service")
        (work / "service/api.go").write_text(service, encoding="utf-8")
        result = subprocess.run(
            ["go", "test", "-count=1", "-v", "./service"],
            cwd=work,
            env={**os.environ, "GOWORK": "off"},
            capture_output=True,
            text=True,
            timeout=120,
        )

    output = result.stdout + result.stderr
    if result.returncode != int(bool(diagnostics)) or "--- SKIP:" in output:
        raise SystemExit(output)
    if diagnostics:
        if "--- FAIL:" not in output or any(text not in output for text in diagnostics):
            raise SystemExit(output)
    elif output.count("--- PASS:") != {"control": 6, "initial": 9, "revised": 8}[suite]:
        raise SystemExit(output)


def main() -> None:
    original = (ROOT / "api.go").read_text(encoding="utf-8")
    reject = "w.WriteHeader(422)"
    field = 'Limit int    `json:"limit"`'
    if original.count(reject) != 1 or original.count(field) != 1:
        raise SystemExit("Expected one rejection and one account limit field in api.go")
    reset = original.replace(reject, f"item.Limit = 40; records[id] = item; {reject}")
    renamed = original.replace(field, field.replace('"limit"', '"Limit"'))

    for suite in ("control", "initial", "revised"):
        run_suite(suite, original)
        if suite == "initial":
            run_suite(suite, reset)
            run_suite(suite, renamed)
            print("The initial Kit suite missed both defects.")
        else:
            saved = 0 if suite == "control" else 17
            run_suite(suite, reset, f'"limit":{saved}', '"limit":40')
            run_suite(suite, renamed, '"limit":40', '"Limit":40')
            print(f"{suite} caught the reset after 422 and the incorrect JSON key.")


if __name__ == "__main__":
    main()
