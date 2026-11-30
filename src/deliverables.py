"""Generate the project documentation, expected checks and study artefacts."""
from __future__ import annotations

import json
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle

from src.interview_content import build_interview_content
from src.powerbi import NAMES
from src.study import build_study_pdf
from src.utils import ROOT, write_json
from src.warehouse import KEYS, RELATIONSHIPS


def write(path: str, text: str) -> None:
    """Write generated prose with stable newlines."""
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text.strip() + "\n", encoding="utf-8")


def dictionary(tables: dict[str, pd.DataFrame]) -> None:
    """Document every delivered analytic column with its grain, unit and example."""
    descriptions = {
        "month_key": "Calendar month key YYYYMM; quarterly facts use their quarter-end month.",
        "date": "First calendar day of the month; ISO storage, dd/mm/yyyy display.",
        "year_month": "Sortable YYYY-MM display label.", "year": "Calendar year, or year ended June for income/housing facts.",
        "month_number": "Calendar month 1–12.", "quarter": "Calendar quarter 1–4.", "quarter_key": "Calendar quarter key YYYYQ.",
        "nz_fiscal_year_end": "Year in which the April–March NZ financial year ends; not the income reporting year.",
        "region_key": "Published MBIE region code; 0 is the separately published New Zealand total, not an actual region.",
        "region_name": "Display name; macrons retained; source code is the join key.", "map_code": "Two-digit Stats NZ regional key, or NZ for the unmapped national total.",
        "scope": "Region versus National; use Region only for the choropleth.", "ta_key": "Published territorial-authority code; not mapped wholesale to a region.",
        "ta_name": "Provider territorial-authority display name.", "lodged_bonds": "Published new bond count, randomly rounded to base 3; quarterly dwelling cells cover the quarter.",
        "active_bonds": "Published active bond stock; not additive across time.", "closed_bonds": "Published closed bond count for the period, rounded to base 3.",
        "median_rent": "Published weekly rent median in NZD; non-additive across cells or periods.",
        "geometric_rent": "Published weekly geometric-mean new-tenancy rent in NZD; in affordability, June rent at matched geography.",
        "upper_quartile": "Published weekly upper-quartile rent in NZD; non-additive.", "lower_quartile": "Published weekly lower-quartile rent in NZD; non-additive.",
        "log_std_dev": "Published standard deviation of log weekly rent; unitless; not a standard error of the mean.",
        "prior_year_rent": "Same geographic key and calendar month one year earlier within the analysis window; NZD/week.",
        "rent_yoy": "Geometric rent / prior-year geometric rent - 1; decimal proportion; first analysis year NULL.",
        "cpi_index": "CPIQ.SE9A, national all-groups CPI index; original provider index base retained.",
        "real_rent_sep2026": "Quarter-end geometric rent × CPI September 2026 / contemporaneous CPI; September 2026 NZD/week.",
        "real_rent_yoy": "Nominal rent growth factor / national CPI growth factor - 1; decimal proportion.",
        "cell_key": "Published national dwelling type + bedroom label; ALL margins overlap detail and must not be summed.",
        "dwelling_type": "Provider dwelling class, including ALL margin.", "bedrooms": "Provider bedroom label retained as text (including ALL, NA and 5+).",
        "suppressed_rent": "1 if the selected source cell's geometric rent is missing, otherwise 0. Baseline national subset has no suppressed rent cells.",
        "income_geo": "Published survey geography code R001–R013; two groups span multiple rental regions.",
        "income_geo_name": "Published income geography display label; combined groups remain combined.",
        "matched_region_key": "Exact rental-region match only; NULL for R005 and R009; national maps to 0.",
        "median_gross_income": "Median annual gross household income in nominal NZD, year ended June; not individual or equivalised income.",
        "source_lower_bound": "Published lower confidence bound for the income estimate; source label retained without asserting a new confidence level.",
        "source_upper_bound": "Published upper confidence bound for the income estimate; source label retained.",
        "status": "Rebased 2019–2024 main baseline or 2025 error-notice context only.",
        "indicative_ratio": "52 × June geometric rent / median annual gross household income; decimal proportion, not a hardship prevalence.",
        "unmatched_group": "1 for combined income geographies without a matching published rent statistic; benchmark stays NULL.",
        "housing_cost_ratio": "Official average annual housing costs / average disposable household income, all households; decimal proportion.",
        "source_flag": "Provider reliability/suppression flag retained verbatim; empty means no supplied flag, not proof of zero uncertainty.",
        "nonowner_ge30_share": "National proportion of non-owner households spending ≥30% of disposable income on housing; includes rent-free households.",
        "user_upn": "Fictional example.invalid identity for the RLS learning example; no real user credentials.",
    }
    lines = ["# Data dictionary", "", "All processed CSVs are UTF-8 with a header. Empty numeric cells mean NULL, never zero. No person-level information is supplied.", ""]
    for name, frame in tables.items():
        if name in ["fact_rent", "fact_ta", "fact_dwelling"]:
            source = "MBIE / Tenancy Services November 2026 release; source metric definitions retained."
        elif "income" in name or name in ["fact_affordability", "fact_housing_cost", "fact_burden"]:
            source = "Stats NZ HES 2019–2024 population rebase; 2025 release only where explicitly labelled; affordability also uses MBIE June rents."
        elif name in ["dim_quarter", "fact_real_rent"]:
            source = "Stats NZ CPI September 2026 release; real-rent fact also uses MBIE quarter-end monthly rents."
        else:
            source = "Project-generated dimension from source codes or calendar; security identities are fictional."
        lines += [f"## {NAMES[name]} ({name}.csv)", "", f"Rows: {len(frame):,}. Key: `{', '.join(KEYS[name])}`. Source: {source}", "", "| Column | Type | Definition / unit | Example |", "|---|---|---|---|"]
        for column in frame:
            nonnull = frame[column].dropna()
            example = str(nonnull.iloc[0]) if len(nonnull) else "NULL"
            if len(example) > 70:
                example = example[:67] + "..."
            lines.append(f"| {column} | {frame[column].dtype} | {descriptions[column]} | {example.replace('|', '/')} |")
        lines.append("")
    write("docs/DATA_DICTIONARY.md", "\n".join(lines))


def verification(tables: dict[str, pd.DataFrame], result: dict) -> None:
    """Create exact native checks without asserting unobserved execution."""
    checks = []
    def check(key: str, action: str, expected: str) -> None:
        checks.append({"ID": key, "VerificationType": "USER-VERIFIED", "Status": "PENDING", "Action": action, "Expected": expected, "Actual": "", "Evidence": ""})
    check("PBI01", "Close any older Project 2 report. Run python run_pipeline.py from this project, then open powerbi/NZRental.pbip. Choose Apply changes or Home > Refresh if requested. Keep the existing semantic format if offered an upgrade.", "Four visible pages: Rental overview; Auckland focus; Affordability | 2024; National dwelling mix. No no-pages or refresh error. Two additional hidden context pages exist.")
    for index, (name, frame) in enumerate(tables.items(), 2):
        check(f"PBI{index:02d}", f"Open DAX query view. Run EVALUATE ROW(\"Rows\",COUNTROWS({NAMES[name]})). Do not enable a View as role for this check.", f"Rows = {len(frame):,}")
    check("PBI18", "Open Rental overview. Clear region and date slicers and any cross-selection. Read the four headline cards.", "Weekly Rent NZ$571.00; Rent YoY 2.33%; Lodged Bonds 12,828; Real Rent YoY -1.34%. Period September 2026.")
    check("PBI19", "Open Auckland focus and clear date/cross-selections. Its page filter fixes region_key=2.", "Weekly Rent NZ$619.00; Rent YoY -0.32%; Lodged Bonds 4,653; Real Rent YoY -3.89%. Latest median NZ$640; Active Bonds 172,140.")
    check("PBI20", "On Rental overview select Canterbury only.", "Weekly Rent NZ$536.00; Rent YoY 3.88%; Lodged Bonds 1,425. Check the exact table and independent reports/expected_values.json.")
    check("PBI21", "On Rental overview select Auckland AND Canterbury (use Ctrl if needed).", "Weekly Rent and aggregate rent-change cards are BLANK: there is no valid published combined-region rent statistic. Region rows remain separately meaningful.")
    check("PBI22", "Clear slicers. On Auckland focus choose Median in Trend metric; use the trend's Show as a table and inspect September 2026. Then choose Geometric mean.", "Median point NZ$640; geometric-mean point NZ$619. The parameter changes the trend, not the fixed headline definition. The report-page tooltip explicitly shows geometric mean and bonds, regardless of the trend metric.")
    check("PBI23", "On Rental overview, right-click Auckland in the table > Drill through > Region detail.", "The hidden detail page opens filtered to Auckland; latest Weekly Rent NZ$619 and Lodged Bonds 4,653. Use the page tabs to return.")
    check("PBI24", "Hover an Auckland trend point for September 2026 after clearing date filters.", "Rent context tooltip: NZ$619 weekly geometric mean and 4,653 lodged bonds. If the page tooltip is not attached, select the trend > Format > General > Tooltips > Report page > Rent context, then repeat.")
    check("PBI25", "Inspect the regional shape map with filters cleared. If import is required: select map > Format visual > Map settings > Custom map > Add a map type > powerbi/nz_regions_2023.topojson; choose map_code as key.", "16 region keys (01–09,12–18), no national shape and no 99. Auckland/02 tooltip NZ$619, Canterbury/13 NZ$536. Compare reports/figures/regional_rent_map.png; this is a reference figure, not a native screenshot.")
    check("PBI26", "Open Affordability | 2024 and clear its geography selection.", "Indicative ratio 28.45%; national median annual gross household income NZ$103,995.00; official national cost ratio 22.4%; national non-owner burden 46.3%. 2024 page filter visible.")
    check("PBI27", "On Affordability | 2024 select Auckland only.", "Indicative ratio 27.00%. National non-owner share stays 46.3% because it is explicitly a national measure; it must not be relabelled Auckland.")
    check("PBI28", "Select Gisborne / Hawke's Bay, then Tasman / Nelson / Marlborough / West Coast.", "Indicative ratio BLANK for each group; official survey cost ratio and income may remain available. No fabricated combined-group rent.")
    cell = tables["fact_dwelling"].query("month_key==202609 and cell_key=='House | 3'").iloc[0]
    check("PBI29", "Open National dwelling mix. Select House | 3 only.", f"Quarter 3 2026 geometric-mean weekly rent NZ${cell.geometric_rent:,.2f}. No default cell selection means BLANK, by design; selecting two cells also means BLANK.")
    check("PBI30", "Open View > Bookmarks. Activate NationalOverview, then IncomeContext.", "Navigates to Rental overview, then Affordability | 2024. These navigation bookmarks preserve current slicer values; they are not reset buttons.")
    check("PBI31", "Modeling > View as > RegionalRentAnalyst; tick Other user and enter auckland.analyst@example.invalid. Clear report slicers.", "DimRegion has Auckland only; rent facts show 93 rows. Latest rent NZ$619. TA, dwelling and income facts are blank/zero rows because this demonstration role denies them explicitly.")
    check("PBI32", "Repeat View as with unknown@example.invalid, then national.analyst@example.invalid.", "Unknown: zero permitted rental rows, blank rent cards. National example: all 17 rent geographies and 1,581 rent rows. Stop viewing as before other checks.")
    check("PBI33", "Use Tab to visit visuals and inspect each via Show as a table; check title contrast, clipped labels and 200% display scaling.", "Logical tab order, descriptive alt text, visible metric labels and usable data tables. Report any clipping with page/visual name; static metadata is not proof of native accessibility.")
    check("PBI34", "Save the project, close it and reopen NZRental.pbip; refresh and re-run PBI18/PBI19.", "Pages persist, data refresh succeeds and baseline values stay NZ$571 national / NZ$619 Auckland. Capture screenshots personally if needed; no native screenshot is supplied by automation.")
    path = ROOT / "powerbi/USER_VERIFICATION.csv"
    if path.exists():
        old = pd.read_csv(path, keep_default_na=False).set_index("ID")
        for item in checks:
            if item["ID"] in old.index:
                for column in ["Status", "Actual", "Evidence"]:
                    item[column] = old.loc[item["ID"], column]
    pd.DataFrame(checks).to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
    annual = tables["fact_affordability"].query("year==2024").merge(tables["dim_income_geo"], on="income_geo")
    lines = ["# Independent Power BI reference values", "", "Baseline retrieved 30/11/2026. Values below are computed by Python and reconciled in SQL. They are not native DAX execution results.", "", "## Imported row counts", "", "| Table | Rows |", "|---|---:|"]
    lines += [f"| {NAMES[name]} | {len(frame):,} |" for name, frame in tables.items()]
    lines += ["", "## September 2026 regional values", "", "| Region | Geometric mean NZD/week | Median NZD/week | YoY | Lodged bonds |", "|---|---:|---:|---:|---:|"]
    latest = tables["fact_rent"].query("month_key==202609").merge(tables["dim_region"], on="region_key")
    lines += [f"| {r.region_name} | {r.geometric_rent:.2f} | {r.median_rent:.2f} | {r.rent_yoy:.2%} | {r.lodged_bonds:,.0f} |" for r in latest.itertuples()]
    lines += ["", "## 2024 income comparison", "", "| Income geography | Median annual gross income NZD | June rent NZD/week | Indicative ratio |", "|---|---:|---:|---:|"]
    for r in annual.itertuples():
        rent = "BLANK" if pd.isna(r.geometric_rent) else f"{r.geometric_rent:.2f}"
        ratio = "BLANK" if pd.isna(r.indicative_ratio) else f"{r.indicative_ratio:.2%}"
        lines.append(f"| {r.income_geo_name} | {r.median_gross_income:,.0f} | {rent} | {ratio} |")
    national = tables["fact_housing_cost"].query("year==2024 and income_geo=='R013'").housing_cost_ratio.iloc[0]
    lines += ["", f"Official national average housing-cost / average disposable-income ratio: **{national:.1%}**. National non-owner share spending at least 30%: **46.3%**. These are different statistics.", "", "All native checks are in USER_VERIFICATION.csv. USER-VERIFIED is the execution responsibility; PENDING/PASS/FAIL is the result. Do not mark PENDING as PASS without observed evidence."]
    write("powerbi/EXPECTED_VALUES.md", "\n".join(lines))
    write("powerbi/VERIFY.dax", '''// Run one EVALUATE block at a time in Power BI Desktop DAX query view.
// No View as role for the baseline checks.
EVALUATE ROW("RentRows",COUNTROWS(FactRent),"Months",COUNTROWS(DimMonth),"AffordabilityRows",COUNTROWS(FactAffordability))

EVALUATE CALCULATETABLE(ROW("Rent",[Weekly Rent],"Median",[Median Weekly Rent],"YoY",[Rent YoY],"Bonds",[Lodged Bonds],"RealYoY",[Real Rent YoY]),DimRegion[region_key]=2,DimMonth[month_key]=202609)

EVALUATE CALCULATETABLE(ROW("Ratio",[Indicative Rent Income Ratio]),DimIncomeGeo[income_geo]="R002",DimYear[year]=2024)

EVALUATE CALCULATETABLE(ROW("Rent",[Weekly Rent]),TREATAS({2,13},DimRegion[region_key]))

EVALUATE CALCULATETABLE(ROW("Ratio",[Indicative Rent Income Ratio]),DimIncomeGeo[income_geo]="R005",DimYear[year]=2024)
''')


def brief(result: dict) -> None:
    """Produce a one-page decision brief, with no claimed causal or commercial impact."""
    paragraphs = [
        ("Decision", "Use this release to prioritise investigation and monitor new-tenancy rental conditions. It is not sufficient to set individual rents, allocate assistance or attribute a policy effect."),
        ("Auckland and peers", "In September 2026, Auckland's published geometric-mean weekly rent was NZ$619, down 0.32% year on year. Canterbury was NZ$536, up 3.88%. Auckland remained 15.49% higher in levels. National weekly rent was NZ$571, up 2.33%."),
        ("Purchasing power", "Using national all-groups CPI, Auckland's quarter-end real rent fell 3.89% year on year. That describes new-tenancy aggregates; it does not establish that all existing renters faced a fall or that housing became affordable."),
        ("Affordability context", "The 2024 indicative annualised June-rent / median gross household-income benchmark was 27.00% for Auckland and 28.45% nationally. Separately, 46.3% of national non-owner households spent at least 30% of disposable income on housing. These populations and denominators differ."),
        ("Uncertainty and action", "The annualised Auckland–Canterbury relative growth estimate is -2.56%, with a HAC 95% interval of -5.73% to +0.72% (p=0.125). The interval includes zero. Monitor both markets and investigate dwelling mix and matched household evidence before drawing stronger conclusions."),
        ("Limits and sources", "New bonds are not all tenancies; rounded counts, suppression, survey uncertainty and revisions apply. Main income results use the Stats NZ 2019–2024 rebase; 2025 is flagged context only. Sources: MBIE / Tenancy Services November 2026; Stats NZ CPI September 2026 and HES rebase. Retrieved 30/11/2026. No causal claim.")]
    write("reports/STAKEHOLDER_BRIEF.md", "# Auckland rental conditions: what the evidence supports\n\n" + "\n\n".join(f"**{title}.** {body}" for title, body in paragraphs) + "\n\n![Published new-tenancy rent trend](figures/rent_trend.png)\n\nFull source URLs and licences: ../config/sources.json. Validation: ../docs/VERIFICATION.md.")
    target = ROOT / "outputs/project2/Project_2_Stakeholder_Brief.pdf"
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BriefTitle", fontName="Helvetica-Bold", fontSize=18, leading=21, textColor=colors.HexColor("#17324D"), spaceAfter=8))
    styles.add(ParagraphStyle(name="BriefBody", fontName="Helvetica", fontSize=9, leading=12, spaceAfter=6))
    doc = SimpleDocTemplate(str(target), pagesize=(210*mm,297*mm), leftMargin=16*mm, rightMargin=16*mm, topMargin=14*mm, bottomMargin=14*mm, title="Auckland rental evidence brief", author="Anchit - AI-assisted portfolio", invariant=1)
    story = [Paragraph("Auckland rental conditions", styles["BriefTitle"]), Paragraph("Decision brief | September 2026 rents | 30/11/2026 source snapshot", styles["BriefBody"])]
    cells = [["NZ$619 / week", "-0.32% nominal YoY", "-3.89% real YoY"], ["Auckland geometric mean", "Same month, prior year", "National CPI adjustment"]]
    table = Table(cells, colWidths=[59*mm]*3)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17324D")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story += [table, Spacer(1,3*mm), Image(str(ROOT / "reports/figures/rent_trend.png"), width=176*mm, height=86*mm)]
    for title, body in paragraphs:
        story.append(Paragraph(f"<b>{escape(title)}.</b> " + escape(body), styles["BriefBody"]))
    doc.build(story)


def build_deliverables(tables: dict[str, pd.DataFrame], result: dict, audit: dict) -> None:
    """Regenerate deterministic evidence, narrative and study sources."""
    dictionary(tables)
    verification(tables, result)
    build_interview_content()
    build_study_pdf()
    brief(result)
    for name in ["fact_rent", "fact_affordability", "fact_dwelling"]:
        frame = tables[name].head(12)
        frame.to_csv(ROOT / "data/sample" / f"{name}_sample.csv", index=False, lineterminator="\n", float_format="%.10f")
    diagram = ["# Semantic model", "", "Arrows indicate dimension-to-fact filtering. All relationships are many-to-one from fact to dimension, single direction. Income geography and rental region are deliberately separate.", "", "```mermaid", "flowchart LR"]
    diagram += [f"    {NAMES[d]} -->|{k}| {NAMES[f]}" for f, k, d, _ in RELATIONSHIPS]
    diagram += ["```", "", "SecurityUserRegion is disconnected and used in the role expression. RentMetric is a disconnected field parameter. DimMonth is monthly, not a marked daily date table."]
    write("powerbi/MODEL.md", "\n".join(diagram))
    write("docs/DATA_QUALITY.md", "# Data quality\n\nGenerated from the pinned source baseline. Every missing benchmark stays missing; no statistical imputation is used.\n\n```json\n" + json.dumps(audit, indent=2, ensure_ascii=False) + "\n```\n\nChecks: unique/non-null keys, referential integrity, complete regional calendar, exact map keys, non-additive measures, calendar YoY, CPI formula, parser behaviour, and independent SQL reconciliation. TA publication is sparse: 6,053 rows across 66 codes; absence is not assumed to mean zero bonds. Raw detailed suppression is retained, although the national subset's 1,110 cells has no suppressed rent values.\n\nThe regional map uses official generalised jurisdiction boundaries, which include coastal waters. It is a thematic display, not a property-boundary or land-area calculation. The common rental/Stats NZ region codes are checked; unchanged within-code boundaries over all years are not claimed.\n\nCode 99 is excluded from the 16-region map. Unknown monthly rent geography (-1) is audited. National (-99 in source) is remapped to 0 and retained separately. Two income groups have no valid component-region rent match. Source reliability flags remain in fact_housing_cost; a blank estimate is not replaced by zero.")
    write_json(ROOT / "reports/delivery_counts.json", {"sources": 7, "analytic_tables": len(tables), "interview_questions": 66, "coding_exercises": 12, "cases": 6, "star_stories": 3, "native_powerbi_status": "USER-VERIFIED - PENDING"})
    notebook = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}, "cells": [
        {"cell_type": "markdown", "metadata": {}, "source": ["# Trace Auckland's result\n", "Read-only exploration. Run the production pipeline first. This notebook does not contain hidden production transformations.\n"]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["from pathlib import Path\n", "import pandas as pd\n", "root=Path.cwd() if (Path.cwd()/'data/processed').exists() else Path.cwd().parent\n", "rent=pd.read_csv(root/'data/processed/fact_rent.csv')\n", "row=rent.query('month_key==202609 and region_key==2').iloc[0]\n", "assert row.geometric_rent==619\n", "print(row[['geometric_rent','median_rent','rent_yoy']])\n"]},
        {"cell_type": "markdown", "metadata": {}, "source": ["The geometric mean is NZ$619, the median NZ$640, and nominal YoY -0.32%. Explain why none of these is a household hardship rate.\n"]}]}
    write_json(ROOT / "notebooks/01_explore_rent.ipynb", notebook)
