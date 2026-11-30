# Project 2 verification — 30 November 2026

The build and automated verification are complete. **Project 2 was accepted by the user on 30/11/2026.** The user explicitly confirmed successful refresh, national Weekly Rent NZ$571.00 and the first ten table counts, then instructed: "Assume all tests are passed, Proceed to next project." The remaining checklist entries are accepted by that instruction, not represented as individually observed execution. See reports/user_acceptance.json and powerbi/USER_VERIFICATION.csv. No desktop applications were controlled, no native screenshots were fabricated, and no Service deployment is claimed.

## Data and SQL checks

| Check | Observed result | Evidence |
|---|---|---|
| Seven pinned source files | All SHA-256 digests match the manifest; offline restoration works | config/sources.json; tests/test_source_integrity.py |
| Typed analytic model | 16 tables; unique keys and valid dimension references | reports/data_quality.json; tests/test_data.py |
| Independent DuckDB rental parse | All 1,581 region-month rows agree with Python | reports/duckdb_verification.json |
| Independent native T-SQL rental parse | All 1,581 rows agree, including calendar YoY/null handling | reports/sqlserver_verification.json |
| Affordability formulas | All 31 rows agree in DuckDB and native SQL Server, including flagged 2025 context and four unmatched group-years | sql/04_validation.sql; reports/sqlserver_verification.json |
| Quarterly real-rent formulas | All 527 rows agree in both SQL engines | reports/duckdb_verification.json; reports/sqlserver_verification.json |
| Native SQL constraints | 16 primary keys and 16 foreign keys created and enforced in NZRentalPortfolioP2 | sql/00_schema.sql; reports/sqlserver_verification.json |
| Native driver/instance | ODBC Driver 17 for SQL Server; .\SQLEXPRESS; Windows authentication | reports/sqlserver_verification.json |
| Statistical test | 92 monthly changes; annualised relative gap −2.5555%, HAC 95% interval −5.7281% to +0.7239%, p=0.1253 | reports/expected_values.json |

Numeric comparisons use matching keys, matching nulls, absolute tolerance 1e-8 and relative tolerance 1e-10. Source rent values are compared exactly at their published integer precision. Formula checks for income and CPI share cleaned component inputs, so they are not described as fully independent-source validation.

## Software and reproducibility checks

- **49 pytest tests pass**, including grain/foreign-key contracts, missing-token rejection, changed-source rejection, archive-path protection, CPI arithmetic, an analytically known growth effect, map keys and PBIR file/field contracts. JUnit evidence: reports/pytest.xml and reports/clean_pytest.xml.
- Ruff passes for src, tests, scripts and run_pipeline.py. `pip check` reports no broken requirements.
- A fresh Python 3.12.14 Windows environment was installed from the pinned local wheels. A project copy with no extracted raw or processed data completed the pipeline, tests, lint, dependency check and saved-artefact checks. The final source was checked again using that isolated environment. Evidence: reports/clean_environment.json and reports/clean_environment.log.
- All **16 processed CSV hashes** match across repeat runs and the isolated build. Evidence: reports/processed_hashes.json and reports/delivery_verification.json. The repeatability verifier reuses one process to avoid duplicating numerical-library memory on a constrained laptop.
- The notebook executes in a fresh Python scope and checks Auckland's source values. The four SQL study exercises execute in DuckDB and natively in SQL Server; the four Python exercises execute and match expected output. Four DAX exercises remain pending native execution.
- The configured GitHub Actions workflow was supplied, but remote GitHub CI and macOS/Linux execution were not performed. Windows is the observed platform. Test output contains 14 upstream Matplotlib/pyparsing deprecation warnings; there are no test failures.

## Saved workbook, PDF and figure checks

- The six-sheet workbook was authored with the bundled spreadsheet library, exported, reopened and rendered. An independent OOXML reader compared **all 988 saved cells** with docs/interview_bank.json. No formula-error cells were found; this is an intentionally text-based study workbook.
- The **36-page PDF** is searchable and includes all 66 questions/model answers, 12 worked exercises, six cases and three STAR outlines. Saved text was compared with canonical content. All pages were rendered; all-page layouts and the final changed coding page were visually inspected.
- The stakeholder PDF is **one page**. Its rendered layout and KPI text were checked. The rental trend and regional map were inspected as research figures, not native Power BI screenshots.
- Evidence: reports/delivery_verification.json and reports/visual_review.json. The XLSX and PDF contain the corrected L02 SQL example with `1.0*` to prevent integer division.

## Power BI static checks and remaining user checks

The native project has **six pages, four visible pages and 41 visuals**. Definition version is **2.0.0**; the connection wrapper is **4.0**. Microsoft JSON schemas, page discovery, model/field references, single-direction relationships, RLS expressions, map keys, descriptive alt text and tab-order uniqueness pass static checks. Evidence: reports/pbir_structure.json and tests/test_powerbi.py.

Static checks do not prove DAX engine execution, map rendering, field-parameter behaviour, drill-through, tooltips, bookmarks, native RLS, accessibility or save/reopen behaviour. Those **34 checks** retain exact steps and expected values in powerbi/USER_VERIFICATION.csv. Their execution responsibility is USER-VERIFIED. The updated results distinguish the user's explicit observations from checks accepted under their instruction to assume all tests passed. Service role assignment and tenant behaviour are not deployed or independently verified.

First native baseline: Rental overview, all slicers cleared → **NZ$571**, **2.33%**, **12,828**, **−1.34%**. Auckland focus → **NZ$619**, **−0.32%**, **4,653**, **−3.89%**. Exact income, table counts and other values are in powerbi/EXPECTED_VALUES.md.

## Issues resolved during verification

SQL Server's automatic schema reflection on replacement tables exceeded the laptop's memory budget during a rerun. The loader now checks database ownership, drops only its known project tables explicitly and recreates them from declared types, avoiding that reflection. The final native load and reconciliation pass. The repeatability check also avoids a second simultaneous numerical-library interpreter.

Native execution found integer division in the original study exercise L02; multiplying the numerator by 1.0 fixes it. Both final study files were regenerated and the corrected example executed natively. Production year-on-year calculations already used floating arithmetic and their reference values did not change.

The final ZIP is checked member-by-member against the working files and has a SHA-256 sidecar. Source licences and the Microsoft schema licence notice are included. Local environments, caches, credentials, raw extraction, temporary files and nested release ZIPs are excluded.
