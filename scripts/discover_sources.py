"""Resolve official downloads and preserve source bytes for the research audit."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RELEASES = {
    "cpi": "https://www.stats.govt.nz/information-releases/consumers-price-index-september-2026-quarter/",
    "income": "https://www.stats.govt.nz/information-releases/household-income-and-housing-cost-statistics-year-ended-june-2025/",
}
RENT = {
    "rent_region.csv": "https://www.tenancy.govt.nz/assets/Uploads/Tenancy/Rental-bond-data/detailed-monthly-region-tenancy-november-2026.csv?m=37aa6d565f752103e084f0aa5fcfdd12d43d5cc0",
    "rent_ta.csv": "https://www.tenancy.govt.nz/assets/Uploads/Tenancy/Rental-bond-data/detailed-monthly-tla-tenancy-november-2026.csv?m=b5db18eecf28e4ad8201e5a54005c172a6ca1c9f",
    "rent_detail.csv": "https://www.tenancy.govt.nz/assets/Uploads/Tenancy/Rental-bond-data/detailed-quarterly-tenancy-q1-2020q3-november-2026.csv?m=4f3640efeb5e0f8924dafa8604038ff73268f643",
}
BOUNDARY = "https://services2.arcgis.com/vKb0s8tBIA3bdocZ/ArcGIS/rest/services/Regional_Council_2023/FeatureServer/0"


def fetch(url: str) -> bytes:
    """Read public data with a bounded timeout; never execute downloaded content."""
    with urlopen(Request(url, headers={"User-Agent": "NZRentalPortfolio/1.0"}), timeout=45) as response:
        return response.read()


def main() -> None:
    """Download rental originals and discover exact Stats NZ asset URLs."""
    raw = ROOT / "data/raw"
    research = raw / "research"
    research.mkdir(parents=True, exist_ok=True)
    tasks = {**{f"research/{k}.html": v for k, v in RELEASES.items()}, **RENT,
             "research/boundary_metadata.json": BOUNDARY + "?f=pjson",
             "regions.geojson": BOUNDARY + "/query?" + urlencode({"where": "1=1", "outFields": "*", "outSR": 4326,
                 "f": "geojson", "returnGeometry": "true", "maxAllowableOffset": 0.005})}
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {name: pool.submit(fetch, url) for name, url in tasks.items()}
        for name, future in futures.items():
            try:
                payload = future.result()
                (raw / name).write_bytes(payload)
                record = {"file": name, "url": tasks[name], "bytes": len(payload), "sha256": sha256(payload).hexdigest()}
                records.append(record)
                print(name, len(payload), flush=True)
            except Exception as error:
                records.append({"file": name, "url": tasks[name], "error": str(error)})
                print(name, type(error).__name__, str(error), flush=True)
    discovered = {}
    for name, url in RELEASES.items():
        path = research / f"{name}.html"
        if path.exists():
            text = unescape(path.read_text(encoding="utf-8")).replace("\\/", "/")
            matches = sorted(set(re.findall(r'(?:https://[^\s"<>]+|/assets/[^\s"<>]+)\.(?:zip|csv|xlsx)', text, flags=re.I)))
            discovered[name] = {"release": url, "downloads": [urljoin(url, m) for m in matches]}
            print(name, json.dumps(discovered[name]), flush=True)
    (research / "discovery.json").write_text(json.dumps({"downloads": records, "stats_assets": discovered}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
