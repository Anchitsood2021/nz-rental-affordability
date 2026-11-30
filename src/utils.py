"""Shared paths, deterministic serialisation and configuration."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, value: Any) -> None:
    """Write portable UTF-8 JSON without platform-dependent newlines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    """Fingerprint a source or output file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def config() -> dict[str, Any]:
    """Load the pinned analysis configuration."""
    return yaml.safe_load((ROOT / "config/project.yaml").read_text(encoding="utf-8"))


def save_frame(name: str, frame: pd.DataFrame) -> None:
    """Write stable CSVs consumed by SQL and Power Query."""
    path = ROOT / "data/processed" / f"{name}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d", float_format="%.10f")
