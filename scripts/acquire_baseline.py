"""Fetch discovered official statistical assets and pin their exact source bytes."""
from __future__ import annotations

from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import urljoin

from discover_sources import RELEASES, fetch

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Locate download filenames case-insensitively and record a source manifest."""
    raw = ROOT / "data/raw"
    record = json.loads((raw / "research/discovery.json").read_text())
    selected = {"cpi": ("-index-numbers.csv", "cpi.csv"), "income": (".zip", "income.zip")}
    sources = []
    for name, (suffix, filename) in selected.items():
        html = unescape((raw / f"research/{name}.html").read_text(encoding="utf-8")).replace("\\/", "/")
        assets = sorted(set(re.findall(r'(?:https://[^\s"<>]+|/assets/[^\s"<>]+)\.(?:zip|csv|xlsx)', html, flags=re.I)))
        matches = [urljoin(RELEASES[name], a) for a in assets if a.lower().endswith(suffix)]
        if len(matches) != 1:
            raise ValueError(f"Expected one {name} {suffix} asset, found {matches}")
        data = fetch(matches[0])
        (raw / filename).write_bytes(data)
        sources.append({"name": name, "file": filename, "download_url": matches[0], "release_url": RELEASES[name],
                        "bytes": len(data), "sha256": sha256(data).hexdigest(), "licence": "CC BY 4.0",
                        "licence_url": "https://www.stats.govt.nz/about-us/copyright/", "attribution": "Stats NZ"})
        print(name, len(data), sha256(data).hexdigest(), flush=True)
    for item in record["downloads"]:
        if item["file"].startswith("research/") or "error" in item:
            continue
        rental = item["file"].startswith("rent_")
        sources.append({"name": Path(item["file"]).stem, "file": item["file"], "download_url": item["url"],
                        "bytes": item["bytes"], "sha256": item["sha256"],
                        "release_url": "https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/" if rental else "https://datafinder.stats.govt.nz/layer/111182-regional-council-2023-generalised/",
                        "licence": "CC BY 3.0 NZ" if rental else "CC BY 4.0",
                        "licence_url": "https://creativecommons.org/licenses/by/3.0/nz/" if rental else "https://creativecommons.org/licenses/by/4.0/",
                        "attribution": "Ministry of Business, Innovation and Employment" if rental else "Stats NZ"})
    for source in sources:
        source["retrieved_date_nz"] = "30/11/2026"
    (ROOT / "config").mkdir(exist_ok=True)
    (ROOT / "config/sources.json").write_text(json.dumps(sources, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
