"""Reproduce the release in a new venv and copy without raw/processed data caches."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Use pinned local wheels for a fresh offline Windows dependency installation."""
    started = time.perf_counter()
    workspace = Path(tempfile.mkdtemp(prefix="clean-check-", dir=ROOT / "tmp"))
    target, environment = workspace / "project", workspace / "venv"
    excluded = {".venv", "node_modules", "tmp", ".git", "__pycache__", ".pytest_cache", ".ruff_cache", "logs", ".pbi"}
    def ignore(directory: str, names: list[str]) -> list[str]:
        result = [n for n in names if n in excluded or n.endswith((".duckdb", ".duckdb.wal", ".inspect.ndjson"))]
        if Path(directory) == ROOT / "data":
            result += ["raw", "processed"]
        if Path(directory) == ROOT / "outputs/project2":
            result += [n for n in names if n.endswith((".zip", ".sha256"))]
        return result
    shutil.copytree(ROOT, target, ignore=ignore)
    log = workspace / "commands.log"
    with log.open("w", encoding="utf-8") as stream:
        def run(command: list[str], label: str) -> None:
            print(label, flush=True)
            subprocess.run(command, cwd=target, check=True, stdout=stream, stderr=subprocess.STDOUT)
        run([sys.executable, "-m", "venv", str(environment)], "Creating isolated environment")
        executable = environment / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        run([str(executable), "-m", "pip", "install", "--no-index", "--find-links", str(ROOT / "tmp/wheels"), "-r", "requirements.txt"], "Installing pinned dependencies from local wheels")
        run([str(executable), "run_pipeline.py"], "Running full pipeline with no raw or processed cache")
        run([str(executable), "-m", "pytest", "--junitxml=reports/clean_pytest.xml"], "Running all tests")
        run([str(executable), "-m", "ruff", "check", "src", "tests", "scripts", "run_pipeline.py"], "Running lint")
        run([str(executable), "-m", "pip", "check"], "Checking dependency consistency")
        run([str(executable), "scripts/verify_delivery.py", "--repeat-pipeline"], "Checking saved artefacts and repeatability")
    expected = json.loads((ROOT / "reports/processed_hashes.json").read_text())
    actual = json.loads((target / "reports/processed_hashes.json").read_text())
    assert actual == expected, "Clean build data hashes differ"
    result = {"status": "PASS", "platform": sys.platform, "python": sys.version.split()[0], "dependency_install": "Fresh venv, offline pinned wheels",
        "input_cache": "Raw and processed data absent before run; restored from snapshot", "processed_hashes_matched": len(actual),
        "pipeline_tests_lint_pipcheck_delivery": "PASS", "elapsed_seconds": round(time.perf_counter()-started, 2),
        "evidence_log": log.relative_to(ROOT).as_posix(), "native_sql_in_clean_environment": "Not run; independently checked in the dedicated host database"}
    (ROOT / "reports/clean_environment.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(target / "reports/clean_pytest.xml", ROOT / "reports/clean_pytest.xml")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
