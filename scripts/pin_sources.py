"""Package downloaded, attributed public sources for deterministic offline runs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Pin approved releases; never silently refresh them during analysis."""
    path = ROOT / "config/sources.json"
    items = json.loads(path.read_text(encoding="utf-8"))
    if not any(x["file"] == "income_rebase.zip" for x in items):
        items.append({"name": "income_rebase", "file": "income_rebase.zip",
            "download_url": "https://www.stats.govt.nz/assets/Methods/Household-Economic-Survey-population-rebase-Year-ended-June-2019-to-2024/Download-data/household-income-and-housing-cost-statistics-population-rebase-years-ended-june-2019-2024.zip",
            "release_url": "https://www.stats.govt.nz/methods/household-economic-survey-population-rebase-year-ended-june-2019-to-2024/",
            "licence": "CC BY 4.0", "licence_url": "https://www.stats.govt.nz/about-us/copyright/",
            "attribution": "Stats NZ", "retrieved_date_nz": "30/11/2026"})
    for item in items:
        data = (ROOT / "data/raw" / item["file"]).read_bytes()
        item.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    path.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8")
    with zipfile.ZipFile(ROOT / "data/source_snapshot.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for item in sorted(items, key=lambda x: x["file"]):
            info = zipfile.ZipInfo(item["file"], (2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (ROOT / "data/raw" / item["file"]).read_bytes())
    print(f"Pinned {len(items)} sources")


if __name__ == "__main__":
    main()
