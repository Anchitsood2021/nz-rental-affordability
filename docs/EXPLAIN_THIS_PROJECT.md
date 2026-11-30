# Explain and defend this project

## 30-second pitch

“I built a reproducible New Zealand rental-market analysis with an Auckland focus. It combines official rental bonds, CPI and household-income releases, checks the results independently in SQL and Python, and packages a native Power BI report. I paid particular attention to source revisions, non-additive rent statistics, geography mismatches and uncertainty, so the findings support investigation without pretending to measure individual hardship.”

## Two-minute walkthrough

Start with the decision: an analyst wants to understand new-tenancy rental conditions and affordability context. Explain the source window and the difference between a rent level and its growth. Auckland's September 2026 geometric mean is NZ$619, down 0.32% nominally and 3.89% in national-CPI-adjusted terms; it remains above Canterbury's NZ$536. Show why the 27.00% Auckland indicative 2024 rent-income benchmark differs from the national 46.3% non-owner survey burden share. Finish with evidence: 1,581 regional rows, 31 benchmark rows and 527 real-rent rows reconciled in SQL; native checks remain user-executed. State the growth-gap interval includes zero.

## Five-minute technical walkthrough

1. Source manifest and snapshot: explain why a release date differs from an observation date.
2. Ingestion: show string-first parsing, known missing tokens and explicit dates; explain the unknown geography audit.
3. Model: show separate monthly, quarterly and annual facts, exact geography matches and non-additive measures.
4. Validation: show independent raw-string SQL parsing, PK/FK checks and one regression test.
5. Communication: show the brief and describe what the evidence cannot establish; distinguish static PBIR checks from native verification.

## Code decisions to be able to explain

`numeric()` preserves confidential cells and rejects unknown tokens. `merge(..., validate='many_to_one')` is a cardinality contract, not merely syntax. The YoY self-join uses an actual calendar key, so sparse TA history does not make row offsets masquerade as years. `restore_sources()` verifies bytes before processing and refuses unsafe archive paths. `assert_match()` checks keys, nulls and numerical tolerance, not only row counts. The SQL loader verifies database ownership before replacing project tables.

The monthly model is deliberately not marked as a contiguous daily date table. Weekly Rent selects one region and the latest month; multiple selected regions return blank. The field parameter chooses two distinct published statistics. The RLS role denies unrelated facts rather than assuming one regional filter protects the whole constellation. The PBIR definition uses 2.0.0 while its connection wrapper uses 4.0; a test guards against the earlier no-pages failure.

`growth_comparison()` first differences a log rent ratio, fits an intercept and uses HAC uncertainty. Annualising the exponential gives a relative growth factor. It is not a causal effect or a percentage-point difference in yearly inflation. Read the limitations before interpreting its p-value.

## File-by-file guide

| File / group | Why it exists |
|---|---|
| README.md | Reproduction, quick start, scope and artefact navigation |
| run_pipeline.py | One logging/CLI entry point; optional SQL Server execution |
| requirements.txt, pyproject.toml | Pinned environment and test/lint configuration |
| config/project.yaml | Pinned analysis window and dedicated SQL instance/database |
| config/sources.json | Exact download URLs, source licences, dates, bytes and hashes |
| data/source_snapshot.zip | Attributed offline source payloads; no live-release drift |
| data/sample/*.csv | Small worked examples; not substitutes for full validation |
| data/processed/*.csv | Sixteen typed tables imported into SQL and Power BI |
| src/utils.py | Stable paths, hashes, JSON/CSV serialisation |
| src/ingest.py | Explicit parsing, separate grains, income matching and quality audit |
| src/warehouse.py | DuckDB/T-SQL reconciliation and ownership-protected SQL load |
| src/analysis.py | KPIs, HAC comparison, sensitivity and publication figures |
| src/powerbi.py | Native model/report authoring, M/DAX, map and interaction definitions |
| src/pbir_validation.py | Loader-level page/version checks beyond JSON schema |
| src/interview_content.py | Canonical 66-question, coding, case and STAR content |
| src/study.py | Searchable, paginated PDF guide with a real contents page |
| src/deliverables.py | Dictionary, exact checks, brief, sample data and notebook |
| sql/00_schema.sql | Generated typed T-SQL DDL with constraints |
| sql/01_duckdb_independent.sql | Raw-string independent rental parsing and calendar comparison |
| sql/02_tsql_independent.sql | Native T-SQL equivalent independent view |
| sql/03_analysis.sql | Latest rents, matched affordability and quarterly real-rent queries |
| sql/04_validation.sql | Native comparison of all 31 benchmark rows, including flagged 2025 context |
| notebooks/01_explore_rent.ipynb | Small read-only trace of Auckland's result |
| powerbi/NZRental.pbip and folders | Native source-controlled report and semantic model |
| powerbi/measures.dax, power_query.m | Exported formulas with explanations and explicit types |
| powerbi/MODEL.md, wireframes.json, theme.json | Model diagram, exact layouts and accessible colour choices |
| powerbi/nz_regions_2023.topojson | Sixteen exact regional map keys, pinned geometry |
| powerbi/BUILD_GUIDE.md, EXPECTED_VALUES.md, VERIFY.dax | Manual opening and exact native verification steps |
| powerbi/USER_VERIFICATION.csv | User responsibility, separate result/evidence fields, initially pending |
| tests/test_data.py | Grain, join, suppression, calendar, CPI and statistical correctness |
| tests/test_powerbi.py, tests/schemas/ | Native file syntax/references and no-pages regression; not a Desktop emulator |
| scripts/discover_sources.py, acquire_baseline.py, resolve_additional_sources.py, pin_sources.py | Explicit source maintenance; not normal pipeline refresh |
| scripts/build_interview_workbook.mjs | Bundled-library workbook export, reopen and six-tab render |
| scripts/verify_delivery.py | Saved-cell/PDF/exercise/notebook checks and repeatability evidence |
| scripts/verify_clean_environment.py | Fresh offline environment and cache-free reproduction check |
| scripts/package_project.py | Reviewed release ZIP and checksum, excluding local dependencies/caches |
| reports/*.json | Actual row counts, SQL comparisons, KPI and delivery evidence |
| reports/figures/*.png | Shareable research figures; not claimed Power BI screenshots |
| docs/PROJECT_2_PLAN.md, RESEARCH.md | Approved scope and historical source/job research |
| docs/METHODOLOGY.md, DATA_DICTIONARY.md, DATA_QUALITY.md | Analytical definitions, every column and exclusions |
| docs/ETHICS_PRIVACY.md | Disclosure, Māori data considerations and honest communication |
| docs/LEARNING_NOTES.md, interview_bank.json | Study plan and canonical interview content |
| docs/VERIFICATION.md, CONTEXT_CARRYOVER.md | Executed evidence, limits and handover state |
| docs/PUBLISHING.md | Exact Git commands, topics, truthful CV and LinkedIn drafts |
| outputs/project2/*.xlsx, *.pdf, *.zip | Review-ready workbook, guides, brief and full repository package |
| .github/workflows/ci.yml | Defined Ubuntu/Windows reproducibility checks; remote run not asserted |
| LICENSE, THIRD_PARTY_NOTICES.md, .gitignore, .env.example | Code/data licence boundaries and safe repository defaults |

## Three truthful STAR stories

**Data quality:** Sources combined geographies differently. The task was to produce a meaningful benchmark. I preserved published groups, validated joins and left four unmatched group-year ratios null. The result is a defensible 31-row benchmark with explicit limitations, not invented regional estimates.

**Engineering:** A dashboard needed reproducible numbers. I pinned seven payloads, built typed tables and reconciled raw-string rental SQL plus benchmark/CPI formulas. The result is 1,581, 31 and 527 checked rows and an explicit native acceptance checklist. State which checks you personally reviewed; do not claim production adoption.

**Communication:** Regional rent paths looked different. I defined a growth comparison, reported HAC uncertainty and a sensitivity, and separated level, change and affordability. The result is a brief reporting −2.56% relative growth with an interval spanning zero. No policy effect or commercial saving is claimed.

These are portfolio outlines. Adapt them to your real contribution and disclose AI assistance. The glossary in LEARNING_NOTES.md and the workbook's common-mistake columns support follow-up practice.
