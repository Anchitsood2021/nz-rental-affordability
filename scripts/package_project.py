"""Build a reviewed source/data/artefact ZIP without local environments or caches."""
from __future__ import annotations

import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {".git", ".venv", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache", "tmp", "logs", ".pbi"}


def main() -> None:
    """Write a deterministic archive and verify its members and content digests."""
    target = ROOT / "outputs/project2/nz-rental-affordability.zip"
    included = []
    # os.walk prunes directory junctions rather than traversing bundled dependencies.
    import os
    for directory, children, names in os.walk(ROOT, followlinks=False):
        children[:] = [n for n in children if n not in EXCLUDED_PARTS]
        for name in names:
            path = Path(directory) / name
            relative = path.relative_to(ROOT)
            if relative.parts[:2] == ("data", "raw"):
                continue
            if name.endswith((".duckdb", ".duckdb.wal", ".inspect.ndjson", ".pyc")) or name in [".env", "localSettings.json"]:
                continue
            if relative.parts[:2] == ("outputs", "project2") and path.suffix in [".zip", ".sha256"]:
                continue
            included.append(path)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(included):
            relative = path.relative_to(ROOT).as_posix()
            info = zipfile.ZipInfo("nz-rental-affordability/" + relative, (2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(included)
        for path in included:
            payload = archive.read("nz-rental-affordability/" + path.relative_to(ROOT).as_posix())
            assert hashlib.sha256(payload).digest() == hashlib.sha256(path.read_bytes()).digest()
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(digest + "  " + target.name + "\n", encoding="ascii")
    print(f"Verified {len(included)} files; {target.stat().st_size:,} bytes; SHA256 {digest}")


if __name__ == "__main__":
    main()
