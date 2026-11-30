"""Find historical income tables and public Stats NZ geography services."""
from __future__ import annotations
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import urlencode, urljoin

from discover_sources import fetch

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Save provider metadata without guessing asset filenames or geographic codes."""
    url = "https://www.stats.govt.nz/methods/household-economic-survey-population-rebase-year-ended-june-2019-to-2024/"
    raw = ROOT / "data/raw"
    html = fetch(url).decode("utf-8")
    (raw / "research/income_rebase.html").write_text(html, encoding="utf-8")
    html = unescape(html).replace("\\/", "/")
    assets = sorted(set(re.findall(r'(?:https://[^\s"<>]+|/assets/[^\s"<>]+)\.(?:zip|csv|xlsx)', html, flags=re.I)))
    print("REBASE", json.dumps([urljoin(url, a) for a in assets]), flush=True)
    for query in ['"Statistical Area 2" "2019" owner:StatsNZ', '"2019" "Higher Geographies"']:
        endpoint = "https://www.arcgis.com/sharing/rest/search?" + urlencode({"q": query, "f": "json", "num": 30})
        data = json.loads(fetch(endpoint))
        print("GEOGRAPHY", json.dumps([{k: item.get(k) for k in ["id", "title", "owner", "type", "url"]} for item in data.get("results", [])]), flush=True)
        (raw / "research/geography_search.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
