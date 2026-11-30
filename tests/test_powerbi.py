"""Static PBIR contracts do not stand in for native Desktop verification."""
import json
import shutil

from jsonschema import Draft7Validator
import pytest
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from src.pbir_validation import validate_report_package
from src.utils import ROOT


def test_microsoft_schemas():
    schemas = json.loads((ROOT / "tests/schemas/microsoft_pbir_schemas.json").read_text())
    registry = Registry().with_resources((url, Resource.from_contents(s, default_specification=DRAFT7)) for url, s in schemas.items())
    count = 0
    for path in (ROOT / "powerbi").rglob("*"):
        if path.suffix in [".json", ".pbip", ".pbir", ".pbism"] and ".pbi" not in path.parts:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "$schema" in data:
                errors = list(Draft7Validator(schemas[data["$schema"]], registry=registry).iter_errors(data))
                assert not errors, str(path) + ": " + "; ".join(e.message for e in errors)
                count += 1
    assert count >= 40


def test_pages_and_old_empty_report_regression(tmp_path):
    path = ROOT / "powerbi/NZRental.Report"
    result = validate_report_package(path)
    assert result["pages"] == ["Overview", "Auckland", "Affordability", "Dwellings", "RegionDetail", "RentTooltip"]
    assert len(result["visible_pages"]) == 4
    target = tmp_path / "Report"
    shutil.copytree(path, target, ignore=shutil.ignore_patterns(".pbi"))
    version = target / "definition/version.json"
    document = json.loads(version.read_text())
    document["version"] = "4.0.0"
    version.write_text(json.dumps(document))
    with pytest.raises(ValueError, match="Unsupported PBIR definition version"):
        validate_report_package(target)


def test_model_and_visual_references():
    model = json.loads((ROOT / "powerbi/NZRental.SemanticModel/model.bim").read_text(encoding="utf-8"))["model"]
    fields = {t["name"]: {c["name"] for c in t["columns"]} | {m["name"] for m in t.get("measures", [])} for t in model["tables"]}
    for relation in model["relationships"]:
        assert relation["fromColumn"] in fields[relation["fromTable"]]
        assert relation["toColumn"] in fields[relation["toTable"]]
        assert relation["crossFilteringBehavior"] == "oneDirection"
    for path in (ROOT / "powerbi/NZRental.Report/definition").rglob("visual.json"):
        visual = json.loads(path.read_text(encoding="utf-8"))["visual"]
        for role in visual["query"]["queryState"].values():
            for projection in role["projections"]:
                item = next(iter(projection["field"].values()))
                assert item["Property"] in fields[item["Expression"]["SourceRef"]["Entity"]]


def test_unrelated_facts_are_denied_by_demo_rls():
    model = json.loads((ROOT / "powerbi/NZRental.SemanticModel/model.bim").read_text(encoding="utf-8"))["model"]
    permissions = {x["name"]: x["filterExpression"] for x in model["roles"][0]["tablePermissions"]}
    for name in ["FactTa", "FactDwelling", "FactIncome", "FactAffordability", "FactHousingCost", "FactBurden"]:
        assert permissions[name] == "FALSE()"
    assert "USERPRINCIPALNAME()" in permissions["DimRegion"]


def test_accessible_titles_and_tab_order():
    for page in (ROOT / "powerbi/NZRental.Report/definition/pages").iterdir():
        if page.is_dir():
            orders = []
            for path in page.rglob("visual.json"):
                data = json.loads(path.read_text(encoding="utf-8"))
                orders.append(data["position"]["tabOrder"])
                assert data["visual"]["visualContainerObjects"]["general"][0]["properties"]["altText"]
            assert len(orders) == len(set(orders))
