"""Reproduce the pinned public-data baseline without opening desktop applications."""
from __future__ import annotations

import argparse
import logging
import sys
import time

from src.utils import ROOT, sha256, write_json


def main() -> None:
    """Run ingestion, independent SQL checks, analysis and deliverable generation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlserver", action="store_true", help="Also load and check the dedicated SQL Server database")
    parser.add_argument("--data-only", action="store_true", help="Build data and checks without report/document generation")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(ROOT / "logs/pipeline.log", encoding="utf-8")])
    from src.ingest import build_tables, restore_sources
    started = time.perf_counter()
    logging.info("Checking pinned source hashes")
    restore_sources()
    tables, audit = build_tables()
    logging.info("Built %s typed tables; reconciling DuckDB", len(tables))
    from src.warehouse import build_duckdb
    sql = build_duckdb(tables)
    if args.sqlserver:
        from src.warehouse import build_sqlserver
        logging.info("Loading and verifying the dedicated SQL Server database")
        try:
            build_sqlserver(tables, sql)
        except Exception as error:
            write_json(ROOT / "reports/sqlserver_verification.json", {"status": "FAILED", "error": str(error)[:1000]})
            raise
    logging.info("Computing statistics and figures")
    from src.analysis import analyse
    results = analyse(tables)
    if not args.data_only:
        from src.powerbi import build_powerbi
        from src.deliverables import build_deliverables
        build_powerbi(tables, results)
        build_deliverables(tables, results, audit)
    hashes = {p.relative_to(ROOT).as_posix(): sha256(p) for p in sorted((ROOT / "data/processed").glob("*.csv"))}
    write_json(ROOT / "reports/processed_hashes.json", hashes)
    logging.info("Complete: %s tables; %.1f seconds", len(tables), time.perf_counter() - started)


if __name__ == "__main__":
    main()
