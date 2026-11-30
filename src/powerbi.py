"""Author a native PBIP with a conservative, schema-checked PBIR definition."""
from __future__ import annotations

import json
from typing import Any
import uuid

import pandas as pd

from src.ingest import REGIONS
from src.pbir_validation import validate_report_package
from src.utils import ROOT, config, write_json
from src.warehouse import RELATIONSHIPS

BASE = "https://developer.microsoft.com/json-schemas/fabric/"
SCHEMA = BASE + "item/report/definition/"
NAMES = {n: "".join(w.title() for w in n.split("_")) for n in ["dim_month", "dim_region", "dim_ta", "dim_quarter", "dim_dwelling",
    "dim_income_geo", "dim_year", "fact_rent", "fact_ta", "fact_real_rent", "fact_dwelling", "fact_income", "fact_affordability",
    "fact_housing_cost", "fact_burden", "security_user_region"]}
CURRENCY = '"NZ$"#,0.00;("NZ$"#,0.00);"NZ$"0.00'


def measures() -> list[dict[str, str]]:
    """Avoid accidental aggregation of published location/period statistics."""
    region = 'IF(HASONEVALUE(DimRegion[region_key]), SELECTEDVALUE(DimRegion[region_key]), IF(NOT ISFILTERED(DimRegion), 0, BLANK()))'
    def rent(column: str, fact: str = "FactRent") -> str:
        return f'VAR r = {region}\nVAR m = MAX({fact}[month_key])\nRETURN IF(NOT ISBLANK(r), CALCULATE(SELECTEDVALUE({fact}[{column}]), KEEPFILTERS(DimRegion[region_key] = r), DimMonth[month_key] = m))'
    definitions = [
        ("Weekly Rent", rent("geometric_rent"), CURRENCY, "Published geometric-mean new-tenancy rent at latest selected month. No geography filter defaults to NZ; multiple selected regions return blank."),
        ("Median Weekly Rent", rent("median_rent"), CURRENCY, "Published median for one location and latest selected month; never summed or pooled."),
        ("Rent YoY", rent("rent_yoy"), "0.00%", "Same calendar month versus previous year, geometric mean. First analysis year is blank."),
        ("Lodged Bonds", rent("lodged_bonds"), "#,0", "Published base-three-rounded new bonds for the latest selected month and one geography."),
        ("Active Bonds", rent("active_bonds"), "#,0", "Published stock at latest selected month; do not sum monthly stocks."),
        ("Real Weekly Rent", rent("real_rent_sep2026", "FactRealRent"), CURRENCY, "Quarter-end published rent in September 2026 NZD using national all-groups CPI."),
        ("Real Rent YoY", rent("real_rent_yoy", "FactRealRent"), "0.00%", "Quarter-end nominal rent growth divided by CPI growth, minus one."),
        ("Data Period", 'FORMAT(MAX(FactRent[month_key]) / 100, "0.00")', "", "Numeric year.month label; the report titles also identify the November 2026 source vintage."),
        ("TA Weekly Rent", 'VAR m = MAX(FactTa[month_key]) RETURN IF(HASONEVALUE(DimTa[ta_key]), CALCULATE(SELECTEDVALUE(FactTa[geometric_rent]), DimMonth[month_key]=m))', CURRENCY, "One territorial authority at latest selected month. TA boundaries are not mapped to regions."),
        ("Dwelling Weekly Rent", 'VAR m=MAX(FactDwelling[month_key]) RETURN IF(HASONEVALUE(DimDwelling[cell_key]), CALCULATE(SELECTEDVALUE(FactDwelling[geometric_rent]),DimMonth[month_key]=m))', CURRENCY, "One published NATIONAL dwelling/bedroom cell at latest quarter end. ALL margins are distinct cells."),
    ]
    for name, column, fmt, description in [
        ("Indicative Rent Income Ratio", "indicative_ratio", "0.00%", "52 times June rent divided by median annual gross household income. Main result excludes 2025 and leaves grouped geographies unmatched."),
        ("Median Household Income", "median_gross_income", CURRENCY, "Median annual gross HOUSEHOLD income; nominal NZD, year ended June, latest eligible year through 2024.")]:
        expr = f'''VAR g=IF(HASONEVALUE(DimIncomeGeo[income_geo]),SELECTEDVALUE(DimIncomeGeo[income_geo]),IF(NOT ISFILTERED(DimIncomeGeo),"R013"))
VAR y=CALCULATE(MAX(FactAffordability[year]),KEEPFILTERS(DimYear[year]<=2024))
RETURN IF(NOT ISBLANK(g),CALCULATE(SELECTEDVALUE(FactAffordability[{column}]),KEEPFILTERS(DimIncomeGeo[income_geo]=g),DimYear[year]=y,KEEPFILTERS(DimYear[year]<=2024)))'''
        definitions.append((name, expr, fmt, description))
    definitions.extend([
        ("Official Housing Cost Ratio", 'VAR g=IF(HASONEVALUE(DimIncomeGeo[income_geo]),SELECTEDVALUE(DimIncomeGeo[income_geo]),IF(NOT ISFILTERED(DimIncomeGeo),"R013")) VAR y=MAX(FactHousingCost[year]) RETURN IF(NOT ISBLANK(g),CALCULATE(SELECTEDVALUE(FactHousingCost[housing_cost_ratio]),KEEPFILTERS(DimIncomeGeo[income_geo]=g),DimYear[year]=y))', "0.0%", "Official average housing costs / average disposable income for all households; different population and denominator from the indicative benchmark."),
        ("Non-owner Burden 30 Percent", 'VAR y=MAX(FactBurden[year]) RETURN CALCULATE(SELECTEDVALUE(FactBurden[nonowner_ge30_share]),DimYear[year]=y)', "0.0%", "National non-owner households spending 30% or more of disposable income on housing; includes rent-free households. Not a regional measure."),
        ("2025 Context Ratio", 'VAR g=SELECTEDVALUE(DimIncomeGeo[income_geo],"R013") RETURN CALCULATE(SELECTEDVALUE(FactAffordability[indicative_ratio]),DimYear[year]=2025,KEEPFILTERS(DimIncomeGeo[income_geo]=g))', "0.00%", "2025 error-notice context only; never used for the headline comparison."),
    ])
    return [{"name": n, "expression": e, "formatString": f, "description": d} for n, e, f, d in definitions]


def m_query(name: str, frame: pd.DataFrame) -> str:
    """Explicit UTF-8, header, null and en-NZ type handling; selectable SQL source."""
    conversions = []
    for column in frame:
        dtype = frame[column].dtype
        kind = "type date" if pd.api.types.is_datetime64_any_dtype(dtype) else "Int64.Type" if pd.api.types.is_integer_dtype(dtype) else "type number" if pd.api.types.is_numeric_dtype(dtype) else "type text"
        conversions.append('{"' + column + '", ' + kind + '}')
    return '\n'.join(['let', f'    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/{name}.csv"), [Delimiter=",", Columns={len(frame.columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),',
        f'    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){{[Schema="dbo", Item="{name}"]}}[Data] else Csv(),',
        '    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),',
        '    Typed = Table.TransformColumnTypes(Nulls, {' + ', '.join(conversions) + '}, "en-NZ")', 'in', '    Typed'])


def build_model(frames: dict[str, pd.DataFrame]) -> dict:
    """Build typed imports, single-direction relationships and scoped learning RLS."""
    tables, queries = [], []
    for source, frame in frames.items():
        name = NAMES[source]
        columns = []
        for column in frame:
            dtype = frame[column].dtype
            data_type = "dateTime" if pd.api.types.is_datetime64_any_dtype(dtype) else "int64" if pd.api.types.is_integer_dtype(dtype) else "double" if pd.api.types.is_numeric_dtype(dtype) else "string"
            c = {"name": column, "dataType": data_type, "sourceColumn": column, "summarizeBy": "none"}
            if data_type == "dateTime":
                c["formatString"] = "dd/MM/yyyy"
            if column.endswith("_key") or column in ["map_code", "income_geo"]:
                c["isHidden"] = True
            columns.append(c)
        query = m_query(source, frame)
        queries.append(f"// {name}\n{query}")
        tables.append({"name": name, "columns": columns, "isHidden": source == "security_user_region",
            "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": query}}]})
    tables.append({"name": "_Measures", "columns": [{"name": "anchor", "dataType": "int64", "sourceColumn": "anchor", "isHidden": True}],
        "partitions": [{"name": "_Measures", "mode": "import", "source": {"type": "m", "expression": "#table(type table[anchor=Int64.Type],{{0}})"}}], "measures": measures()})
    tables.append({"name": "RentMetric", "columns": [
        {"name": "Metric", "dataType": "string", "type": "calculatedTableColumn", "sourceColumn": "[Value1]", "sortByColumn": "Order", "relatedColumnDetails": {"groupByColumns": [{"groupingColumn": "Fields"}]}},
        {"name": "Fields", "dataType": "string", "type": "calculatedTableColumn", "sourceColumn": "[Value2]", "isHidden": True,
         "extendedProperties": [{"name": "ParameterMetadata", "type": "json", "value": {"version": 3, "kind": 2}}]},
        {"name": "Order", "dataType": "int64", "type": "calculatedTableColumn", "sourceColumn": "[Value3]", "isHidden": True}],
        "partitions": [{"name": "RentMetric", "mode": "import", "source": {"type": "calculated", "expression": '{("Geometric mean", NAMEOF(\'_Measures\'[Weekly Rent]), 0), ("Median", NAMEOF(\'_Measures\'[Median Weekly Rent]), 1)}'}}]})
    relationships = [{"name": str(uuid.uuid5(uuid.NAMESPACE_URL, f"nzrent/{f}/{k}/{d}")), "fromTable": NAMES[f], "fromColumn": k,
        "toTable": NAMES[d], "toColumn": t, "fromCardinality": "many", "toCardinality": "one", "crossFilteringBehavior": "oneDirection"} for f, k, d, t in RELATIONSHIPS]
    allow = 'SELECTCOLUMNS(FILTER(SecurityUserRegion,LOWER(SecurityUserRegion[user_upn])=LOWER(USERPRINCIPALNAME())),"Allowed",SecurityUserRegion[region_key])'
    permissions = [{"name": "DimRegion", "filterExpression": f"DimRegion[region_key] IN {allow}"},
        {"name": "SecurityUserRegion", "filterExpression": "LOWER(SecurityUserRegion[user_upn])=LOWER(USERPRINCIPALNAME())"}]
    # This demonstration role intentionally has no access to unrelated national/TA/income facts.
    permissions += [{"name": NAMES[name], "filterExpression": "FALSE()"} for name in ["fact_ta", "fact_dwelling", "fact_income", "fact_affordability", "fact_housing_cost", "fact_burden"]]
    expressions = [{"name": name, "kind": "m", "expression": '"' + value.replace('"', '""') + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'}
        for name, value in {"DataFolder": (ROOT / "data/processed").as_posix(), "DataBackend": "CSV", "SqlServer": config()["sqlserver"], "SqlDatabase": config()["sqlserver_database"]}.items()]
    (ROOT / "powerbi/power_query.m").write_text("\n\n".join(queries) + "\n", encoding="utf-8")
    (ROOT / "powerbi/measures.dax").write_text("\n\n".join(f"// {m['description']}\n{m['name']} =\n{m['expression']}" for m in measures()) + "\n", encoding="utf-8")
    return {"name": "NZRental", "compatibilityLevel": 1601, "model": {"culture": "en-NZ", "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "discourageImplicitMeasures": True, "tables": tables, "relationships": relationships, "expressions": expressions,
        "roles": [{"name": "RegionalRentAnalyst", "modelPermission": "read", "tablePermissions": permissions}],
        "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}}


def literal(value: Any) -> dict:
    """Encode a formatting value as a semantic expression."""
    encoded = "'" + value.replace("'", "''") + "'" if isinstance(value, str) else str(value).lower() if isinstance(value, bool) else f"{value}D"
    return {"expr": {"Literal": {"Value": encoded}}}


def field(table: str, column: str, measure: bool = False) -> dict:
    """Reference a typed column or explicit measure."""
    return {"Measure" if measure else "Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": column}}


def projection(table: str, column: str, measure: bool = False) -> dict:
    """Bind one field well."""
    return {"field": field(table, column, measure), "queryRef": f"{table}.{column}", "nativeQueryRef": column}


def visual(name: str, kind: str, title: str, x: int, y: int, w: int, h: int, order: int, roles: dict) -> dict:
    """Create a keyboard-ordered visual with descriptive alternative text."""
    return {"$schema": SCHEMA + "visualContainer/2.4.0/schema.json", "name": name,
        "position": {"x": x, "y": y, "z": order, "width": w, "height": h, "tabOrder": order},
        "visual": {"visualType": kind, "query": {"queryState": {r: {"projections": p} for r, p in roles.items()}},
        "visualContainerObjects": {"title": [{"properties": {"show": literal(True), "text": literal(title), "fontSize": literal(12), "fontColor": {"solid": {"color": literal("#17324D")}}}}],
            "general": [{"properties": {"altText": literal(title + ". Official public aggregates; new tenancies are not all rentals. Show as a table is available.")}}]}}}


def categorical_filter(name: str, table: str, column: str, values: list) -> dict:
    """Use explicit in-list filters for geography and baseline year."""
    return {"name": name, "field": field(table, column), "type": "Categorical", "filter": {"Version": 2,
        "From": [{"Name": "s", "Entity": table, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": column}}],
            "Values": [[{"Literal": {"Value": "'" + v + "'" if isinstance(v, str) else str(v) + "L"}}] for v in values]}}}]}}


def topology() -> dict:
    """Convert provider polygon rings to unquantised TopoJSON; retain exact map keys."""
    geo = json.loads((ROOT / "data/raw/regions.geojson").read_text(encoding="utf-8"))
    arcs, geometries = [], []
    for item in geo["features"]:
        code = int(item["properties"]["REGC2023_V1_00"])
        if code not in REGIONS:
            continue
        geometry = item["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        indices = []
        for polygon in polygons:
            rings = []
            for ring in polygon:
                rings.append([len(arcs)])
                arcs.append(ring)
            indices.append(rings)
        geometries.append({"type": "MultiPolygon", "id": f"{code:02d}", "properties": {"map_code": f"{code:02d}", "name": REGIONS[code]}, "arcs": indices})
    return {"type": "Topology", "objects": {"regions": {"type": "GeometryCollection", "geometries": geometries}}, "arcs": arcs}


def build_report() -> None:
    """Author overview, Auckland, affordability, dwelling and contextual pages."""
    report = ROOT / "powerbi/NZRental.Report"
    definition = report / "definition"
    write_json(definition / "version.json", {"$schema": SCHEMA + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    theme = {"name": "Harbour Housing", "dataColors": ["#17324D", "#007F86", "#AD611B", "#72548D"], "background": "#FFFFFF", "foreground": "#17324D", "tableAccent": "#007F86",
        "textClasses": {"title": {"fontFace": "Segoe UI", "fontSize": 14, "color": "#17324D"}, "label": {"fontFace": "Segoe UI", "fontSize": 11, "color": "#334E68"}}}
    write_json(ROOT / "powerbi/theme.json", theme)
    write_json(report / "StaticResources/RegisteredResources/HarbourHousing.json", theme)
    topo = topology()
    write_json(ROOT / "powerbi/nz_regions_2023.topojson", topo)
    write_json(report / "StaticResources/RegisteredResources/nz_regions_2023.topojson", topo)
    write_json(definition / "report.json", {"$schema": SCHEMA + "report/1.0.0/schema.json", "layoutOptimization": "None",
        "themeCollection": {"customTheme": {"name": "HarbourHousing", "reportVersionAtImport": "4.0", "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [
            {"name": "HarbourHousing", "path": "HarbourHousing.json", "type": "CustomTheme"},
            {"name": "nz_regions_2023", "path": "nz_regions_2023.topojson", "type": "ShapeMap"}]}]})
    pages = [("Overview", "Rental overview"), ("Auckland", "Auckland focus"), ("Affordability", "Affordability | 2024"),
             ("Dwellings", "National dwelling mix"), ("RegionDetail", "Region detail"), ("RentTooltip", "Rent context")]
    write_json(definition / "pages/pages.json", {"$schema": SCHEMA + "pagesMetadata/1.0.0/schema.json", "pageOrder": [p[0] for p in pages], "activePageName": "Overview"})
    wireframes = []
    def m(name: str) -> dict:
        return projection("_Measures", name, True)
    for name, label in pages:
        page = {"$schema": SCHEMA + "page/2.0.0/schema.json", "name": name, "displayName": label, "displayOption": "FitToPage", "width": 1280, "height": 720}
        visuals = []
        if name in ["Overview", "Auckland", "RegionDetail"]:
            for i, measure in enumerate(["Weekly Rent", "Rent YoY", "Lodged Bonds", "Real Rent YoY"]):
                visuals.append(visual(name + f"_Card{i}", "card", measure + (" | NZD/week" if i == 0 else " | quarter end" if i == 3 else ""), 15 + i * 250, 15, 240, 105, i, {"Values": [m(measure)]}))
            visuals.append(visual(name + "_Region", "slicer", "One region; clear = New Zealand", 1020, 15, 245, 105, 4, {"Values": [projection("DimRegion", "region_name")]}))
            visuals.append(visual(name + "_Date", "slicer", "Month range | source to Sep 2026", 15, 130, 485, 80, 5, {"Values": [projection("DimMonth", "date")]}))
            visuals.append(visual(name + "_Trend", "lineChart", "Weekly rent | selected metric | unadjusted for dwelling mix", 15, 225, 780, 270, 6,
                {"Category": [projection("DimMonth", "year_month")], "Y": [m("Weekly Rent")]}))
            visuals[-1]["visual"]["query"]["queryState"]["Y"]["fieldParameters"] = [{"parameterExpr": field("RentMetric", "Fields"), "index": 0, "length": 1}]
            visuals[-1]["visual"]["visualContainerObjects"]["visualTooltip"] = [{"properties": {"show": literal(True), "type": literal("ReportPage"), "section": literal("RentTooltip")}}]
            visuals.append(visual(name + "_Metric", "slicer", "Trend metric | one selection", 520, 130, 475, 80, 9, {"Values": [projection("RentMetric", "Metric")]}))
            if name == "Overview":
                map_visual = visual("Overview_Map", "shapeMap", "Regional rent | NZD/week | 2023 boundaries", 815, 225, 450, 475, 7,
                    {"Category": [projection("DimRegion", "map_code")], "Value": [m("Weekly Rent")], "Tooltips": [projection("DimRegion", "region_name"), m("Rent YoY")]})
                map_visual["visual"]["objects"] = {"shape": [{"properties": {"map": {"geoJson": {"type": literal("custom"), "name": literal("nz_regions_2023"),
                    "content": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": "nz_regions_2023"}}}}}, "projectionEnum": literal("mercator")}}]}
                map_visual["filterConfig"] = {"filters": [categorical_filter("MapRegionsOnly", "DimRegion", "scope", ["Region"])]}
                visuals.append(map_visual)
            else:
                visuals.append(visual(name + "_Metrics", "tableEx", "Exact values | latest selected month", 815, 225, 450, 475, 7,
                    {"Values": [projection("DimRegion", "region_name"), m("Weekly Rent"), m("Median Weekly Rent"), m("Active Bonds")]}))
            visuals.append(visual(name + "_Table", "tableEx", "Published values; right-click a region for drill-through", 15, 510, 780, 190, 8,
                {"Values": [projection("DimRegion", "region_name"), m("Weekly Rent"), m("Median Weekly Rent"), m("Rent YoY")]}))
            if name == "Auckland":
                page["filterConfig"] = {"filters": [categorical_filter("AucklandOnly", "DimRegion", "region_key", [2])]}
            if name == "RegionDetail":
                page.update({"type": "Drillthrough", "visibility": "HiddenInViewMode", "pageBinding": {"name": "RegionBinding", "type": "Drillthrough", "parameters": [{"name": "Region", "fieldExpr": field("DimRegion", "region_name")}], "acceptsFilterContext": "Default"}})
        elif name == "Affordability":
            for i, measure in enumerate(["Indicative Rent Income Ratio", "Median Household Income", "Official Housing Cost Ratio", "Non-owner Burden 30 Percent"]):
                titles = ["Indicative rent / gross income", "Median gross household income | NZD", "Official cost / disposable income", "National non-owner burden ≥30%"]
                visuals.append(visual(name + f"_Card{i}", "card", titles[i], 15 + i * 315, 15, 305, 110, i, {"Values": [m(measure)]}))
            visuals.append(visual(name + "_Geo", "slicer", "Published income geography (groups preserved)", 15, 140, 600, 100, 4, {"Values": [projection("DimIncomeGeo", "income_geo_name")]}))
            visuals.append(visual(name + "_Table", "tableEx", "2024 only | indicative benchmark is NOT a hardship rate", 15, 255, 1250, 440, 5,
                {"Values": [projection("DimIncomeGeo", "income_geo_name"), m("Median Household Income"), m("Indicative Rent Income Ratio"), m("Official Housing Cost Ratio")]}))
            page["filterConfig"] = {"filters": [categorical_filter("IncomeYear2024", "DimYear", "year", [2024])]}
        elif name == "Dwellings":
            visuals.append(visual(name + "_Cell", "slicer", "Select ONE national dwelling / bedroom cell", 15, 15, 600, 180, 0, {"Values": [projection("DimDwelling", "cell_key")]}))
            visuals.append(visual(name + "_Rent", "card", "National cell rent | NZD/week", 640, 15, 625, 180, 1, {"Values": [m("Dwelling Weekly Rent")]}))
            visuals.append(visual(name + "_Trend", "lineChart", "Quarterly published cells | ALL margins are not additive", 15, 215, 1250, 480, 2,
                {"Category": [projection("DimMonth", "year_month")], "Y": [m("Dwelling Weekly Rent")]}))
        else:
            page.update({"width": 400, "height": 260, "type": "Tooltip", "visibility": "HiddenInViewMode", "pageBinding": {"name": "RentBinding", "type": "Tooltip", "parameters": [{"name": "Region", "fieldExpr": field("DimRegion", "region_name")}]}})
            visuals.append(visual("Tooltip_Rent", "card", "Published weekly geometric mean", 10, 10, 380, 110, 0, {"Values": [m("Weekly Rent")]}))
            visuals.append(visual("Tooltip_Bonds", "card", "Rounded new bonds", 10, 135, 380, 110, 1, {"Values": [m("Lodged Bonds")]}))
        write_json(definition / "pages" / name / "page.json", page)
        for item in visuals:
            write_json(definition / "pages" / name / "visuals" / item["name"] / "visual.json", item)
            wireframes.append({"page": label, "visual": item["name"], "position": item["position"], "type": item["visual"]["visualType"]})
    write_json(ROOT / "powerbi/wireframes.json", wireframes)
    write_json(definition / "bookmarks/bookmarks.json", {"$schema": SCHEMA + "bookmarksMetadata/1.0.0/schema.json", "items": [{"name": "NationalOverview"}, {"name": "IncomeContext"}]})
    for name, page in [("NationalOverview", "Overview"), ("IncomeContext", "Affordability")]:
        write_json(definition / "bookmarks" / (name + ".bookmark.json"), {"$schema": SCHEMA + "bookmark/1.0.0/schema.json", "name": name, "displayName": name,
            "options": {"suppressData": True, "suppressDisplay": True}, "explorationState": {"version": "1.3", "activeSection": page, "sections": {page: {"visualContainers": {}}}}})


def build_powerbi(frames: dict[str, pd.DataFrame], results: dict, rebuild: bool = False) -> None:
    """Preserve user report edits; only update the portable DataFolder on repeat runs."""
    model_path = ROOT / "powerbi/NZRental.SemanticModel/model.bim"
    if model_path.exists() and not rebuild:
        model = json.loads(model_path.read_text(encoding="utf-8"))
        for expr in model["model"]["expressions"]:
            if expr["name"] == "DataFolder":
                expr["expression"] = '"' + (ROOT / "data/processed").as_posix() + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
        write_json(model_path, model)
    else:
        write_json(model_path, build_model(frames))
        write_json(model_path.parent / "definition.pbism", {"$schema": BASE + "item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}})
        write_json(ROOT / "powerbi/NZRental.Report/definition.pbir", {"$schema": BASE + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": "../NZRental.SemanticModel"}}})
        write_json(ROOT / "powerbi/NZRental.pbip", {"$schema": BASE + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": "NZRental.Report"}}], "settings": {"enableAutoRecovery": True}})
        build_report()
    checked = validate_report_package(ROOT / "powerbi/NZRental.Report")
    checked["native_desktop_status"] = "USER-VERIFIED - pending user execution"
    write_json(ROOT / "reports/pbir_structure.json", checked)
