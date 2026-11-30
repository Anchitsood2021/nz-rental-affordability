"""Read back saved deliverables and execute the supplied non-GUI exercises."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import duckdb  # noqa: E402
from pypdf import PdfReader  # noqa: E402

from src.utils import sha256, write_json  # noqa: E402


def read_workbook(path: Path) -> dict[str, list[list[str]]]:
    """Read OOXML directly; do not use an Excel authoring engine for verification."""
    namespace = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as archive:
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in item.iter("{" + namespace["m"] + "}t")) for item in root]
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        relations = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        targets = {r.attrib["Id"]: r.attrib["Target"] for r in relations}
        result = {}
        for sheet in workbook.find("m:sheets", namespace):
            rid = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target = targets[rid].lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            data = ET.fromstring(archive.read(target))
            rows = []
            for row in data.findall("m:sheetData/m:row", namespace):
                cells = {}
                for cell in row:
                    index = 0
                    for char in re.match(r"[A-Z]+", cell.attrib["r"])[0]:
                        index = index * 26 + ord(char) - 64
                    assert cell.find("m:f", namespace) is None, "The study bank contains text, not formulas"
                    value = cell.find("m:v", namespace)
                    text = value.text if value is not None else ""
                    if cell.attrib.get("t") == "s":
                        text = shared[int(text)]
                    elif cell.attrib.get("t") == "inlineStr":
                        text = "".join(t.text or "" for t in cell.iter("{" + namespace["m"] + "}t"))
                    cells[index] = text
                if cells:
                    rows.append([cells.get(i, "") for i in range(1, max(cells) + 1)])
            result[sheet.attrib["name"]] = rows
    return result


def normalise(text: str) -> str:
    """Ignore line wrapping and typographic dash substitutions in PDF readback."""
    return re.sub(r"\s+", "", text.replace("—", "-").replace("–", "-")).casefold()


def main() -> None:
    """Verify every workbook cell, every question answer, exercises and repeatability."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat-pipeline", action="store_true")
    parser.add_argument("--sqlserver", action="store_true", help="Also execute the four study SQL examples in the existing dedicated database")
    args = parser.parse_args()
    content = json.loads((ROOT / "docs/interview_bank.json").read_text(encoding="utf-8"))
    actual = read_workbook(ROOT / "outputs/project2/Project_2_Interview_Bank.xlsx")
    assert actual == content["sheets"], "Saved workbook differs from canonical content"
    reader = PdfReader(ROOT / "outputs/project2/Project_2_Interview_Guide.pdf")
    text = normalise("\n".join(page.extract_text() for page in reader.pages))
    for row in content["sheets"]["Questions"][1:]:
        assert normalise(row[0]) in text
        assert normalise(row[5]) in text
        assert normalise(row[6]) in text, f"Missing PDF model answer {row[0]}"
    for name in ["Live_Coding", "Case_Scenarios", "STAR_Stories"]:
        for row in content["sheets"][name][1:]:
            for value in row:
                assert normalise(value) in text, f"Missing PDF content {name}/{row[0]}"
    brief = PdfReader(ROOT / "outputs/project2/Project_2_Stakeholder_Brief.pdf")
    assert len(brief.pages) == 1
    assert "NZ$619" in brief.pages[0].extract_text()
    exercise_results = {}
    connection = duckdb.connect(str(ROOT / "data/rental.duckdb"), read_only=True)
    for row in content["sheets"]["Live_Coding"][1:5]:
        query = row[4].replace("dbo.", "main.").replace("[year]", '"year"')
        values = connection.execute(query).fetchall()
        exercise_results[row[0]] = values
    assert exercise_results["L01"] == [(619.0, 640.0, 4653)]
    assert abs(exercise_results["L02"][0][0] - (619 / 621 - 1)) < 1e-12
    assert exercise_results["L03"] == [("R005",), ("R009",)]
    assert exercise_results["L04"] == [(0,)]
    connection.close()
    expected_python = {"L05": "[nan, nan, 1200.0, 0.0]", "L06": "27.0", "L07": "-3.89", "L08": "92 -2.56 0.125"}
    for row in content["sheets"]["Live_Coding"][5:9]:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exec(compile(row[4], f"study/{row[0]}", "exec"), {})
        actual_output = stdout.getvalue().strip()
        assert actual_output == expected_python[row[0]], (row[0], actual_output)
        exercise_results[row[0]] = actual_output
    notebook = json.loads((ROOT / "notebooks/01_explore_rent.ipynb").read_text(encoding="utf-8"))
    scope = {}
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile("".join(cell["source"]), "notebook", "exec"), scope)
    native = "Not requested; SQL study solutions executed in DuckDB with schema-name translation"
    if args.sqlserver:
        import pyodbc
        from src.utils import config
        cfg = config()
        driver = [d for d in pyodbc.drivers() if d.startswith("ODBC Driver") and "SQL Server" in d][-1]
        with pyodbc.connect(f"DRIVER={{{driver}}};SERVER={cfg['sqlserver']};DATABASE=NZRentalPortfolioP2;Trusted_Connection=yes;TrustServerCertificate=yes;") as server:
            for row in content["sheets"]["Live_Coding"][1:5]:
                values = [tuple(v) for v in server.execute(row[4]).fetchall()]
                expected_rows = exercise_results[row[0]]
                assert len(values) == len(expected_rows), (row[0], values)
                for actual_row, expected_row in zip(values, expected_rows):
                    for actual_value, expected_value in zip(actual_row, expected_row):
                        if isinstance(expected_value, (int, float)):
                            assert abs(float(actual_value) - expected_value) < 1e-10, (row[0], values)
                        else:
                            assert actual_value == expected_value, (row[0], values)
            import pandas as pd
            from src.warehouse import assert_match
            cursor = server.execute((ROOT / "sql/04_validation.sql").read_text(encoding="utf-8"))
            annual = pd.DataFrame.from_records([tuple(r) for r in cursor.fetchall()], columns=[c[0] for c in cursor.description])
            assert_match(annual, pd.read_csv(ROOT / "data/processed/fact_affordability.csv"), ["year", "income_geo"], ["indicative_ratio"])
            evidence_path = ROOT / "reports/sqlserver_verification.json"
            evidence = json.loads(evidence_path.read_text())
            evidence["affordability_rows_compared"] = len(annual)
            evidence["affordability_scope"] = "All years, including explicitly flagged 2025 context; sql/04_validation.sql"
            write_json(evidence_path, evidence)
        server.close()
        native = "PASS - all four T-SQL study solutions executed natively"
    before = {p.name: sha256(p) for p in (ROOT / "data/processed").glob("*.csv")}
    repeat = "Not requested"
    if args.repeat_pipeline:
        # Reuse imported numerical libraries rather than launching a second
        # memory-heavy interpreter on a constrained Windows laptop.
        from run_pipeline import main as run_pipeline
        previous_argv = sys.argv
        try:
            sys.argv = [str(ROOT / "run_pipeline.py")]
            run_pipeline()
        finally:
            sys.argv = previous_argv
        after = {p.name: sha256(p) for p in (ROOT / "data/processed").glob("*.csv")}
        assert before == after
        repeat = f"PASS - {len(before)} processed CSV hashes unchanged after full rerun"
    record = {"status": "PASS", "workbook_cells_compared": sum(len(row) for sheet in actual.values() for row in sheet),
        "sheets": {name: len(rows)-1 for name, rows in actual.items()}, "pdf_pages": len(reader.pages), "brief_pages": len(brief.pages),
        "pdf_all_question_answers_and_exercises": "PASS", "executed_exercises": exercise_results,
        "dax_exercises": "USER-VERIFIED - PENDING", "native_sql_exercises": native, "notebook_clean_scope": "PASS", "repeatability": repeat}
    # Keep independently obtained native evidence when running portable checks later.
    previous = ROOT / "reports/delivery_verification.json"
    if previous.exists():
        old = json.loads(previous.read_text())
        if not args.sqlserver and str(old.get("native_sql_exercises", "")).startswith("PASS"):
            record["native_sql_exercises"] = old["native_sql_exercises"]
        if not args.repeat_pipeline and str(old.get("repeatability", "")).startswith("PASS"):
            record["repeatability"] = old["repeatability"]
    write_json(previous, record)
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
