# NZ Rental Market & Housing Affordability Insights

[Full project ZIP, data and checksums](https://github.com/Anchitsood2021/nz-rental-affordability/releases/tag/v1.0.0) · [Publication contents](docs/PUBLICATION.md)

Project 2 of a five-project New Zealand analyst portfolio. Built for an Auckland-focused housing analyst, with official public data and a reproducible Python → T-SQL / DuckDB → Power BI workflow. No desktop automation is required.

**September 2026:** Auckland geometric-mean new-tenancy rent **NZ$619/week**, nominal YoY **−0.32%**, real YoY **−3.89%** using national CPI. Canterbury is NZ$536/week. These are aggregate new-tenancy signals, not individual household hardship measures or causal findings.

![Published rental trend](reports/figures/rent_trend.png)

## Start here (existing delivered environment: under 10 minutes)

From this folder in PowerShell:

```powershell
.venv\Scripts\python.exe run_pipeline.py
.venv\Scripts\python.exe -m pytest
```

Then open `powerbi/NZRental.pbip` yourself, click **Apply changes / Refresh** if prompted, and follow [BUILD_GUIDE](powerbi/BUILD_GUIDE.md). Check NZ$571 nationally and NZ$619 on Auckland focus. On 30/11/2026 the user accepted Project 2 after confirming the refresh, national weekly rent and the first ten table counts, and instructed that remaining checks be assumed passed. [USER_VERIFICATION.csv](powerbi/USER_VERIFICATION.csv) distinguishes explicit confirmations from that acceptance; [user_acceptance.json](reports/user_acceptance.json) records the evidence. No assistant desktop control or unobserved native execution is claimed.

## Fresh checkout

Requires Python 3.12 and Power BI Desktop for the optional native report. Python installation and initial dependency downloads are outside the ten-minute existing-environment walkthrough.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe run_pipeline.py
.venv\Scripts\python.exe -m pytest
```

macOS/Linux data-only workflow: `python3.12 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python run_pipeline.py`, `.venv/bin/python -m pytest`. Power BI Desktop is Windows-only. Windows is the executed baseline; CI defines Ubuntu/Windows checks but remote CI is not claimed as executed.

The pipeline restores seven pinned, licensed source files from `data/source_snapshot.zip`; it never silently downloads a new vintage. It writes 16 analytic tables, reconciles all regional rents independently in DuckDB, runs the statistical comparison, and builds the PBIP, figures, documentation, notebook and PDFs. Existing user PBIP edits and recorded user-verification outcomes are preserved; only the data-folder parameter is refreshed on repeat runs. Interview content comes from `src/interview_content.py`; the supplied XLSX is a verified release artefact. Reauthoring it uses the optional bundled-library JavaScript script described below.

## Optional SQL Server build

SQL Server Express and Microsoft ODBC Driver 18 are supported. Set the instance in `config/project.yaml` (default `.\SQLEXPRESS`) and use Windows authentication:

```powershell
.venv\Scripts\python.exe run_pipeline.py --sqlserver
```

The loader creates only **NZRentalPortfolioP2**. It refuses writes to an existing database unless its Project 2 ownership marker matches. It loads typed tables with 16 primary keys and 16 foreign keys and executes the independent T-SQL comparison. Project 1 databases are outside this loader's scope. To use SQL in Power BI, set DataBackend=`SQLServer` in Transform data → Manage parameters after the loader succeeds. CSV remains the portable default.

## What to review

- [Stakeholder brief](outputs/project2/Project_2_Stakeholder_Brief.pdf), [methodology](docs/METHODOLOGY.md), [data dictionary](docs/DATA_DICTIONARY.md), [data quality](docs/DATA_QUALITY.md).
- [Native Power BI project](powerbi/NZRental.pbip), [model diagram](powerbi/MODEL.md), [DAX](powerbi/measures.dax), [Power Query](powerbi/power_query.m), [expected values](powerbi/EXPECTED_VALUES.md).
- [66-question interview workbook](outputs/project2/Project_2_Interview_Bank.xlsx), [study PDF](outputs/project2/Project_2_Interview_Guide.pdf), [learning notes](docs/LEARNING_NOTES.md), [project explanation](docs/EXPLAIN_THIS_PROJECT.md).
- [Verification evidence](docs/VERIFICATION.md), [ethics/privacy](docs/ETHICS_PRIVACY.md), [publishing/CV/LinkedIn guide](docs/PUBLISHING.md), [source manifest](config/sources.json).

## Important interpretation limits

The 2024 indicative benchmark uses **52 × June geometric-mean rent ÷ median annual gross household income** at the same published geography. Auckland is 27.00%, NZ 28.45%. It is not a household burden prevalence. The separate national non-owner housing-cost threshold share is 46.3%, using disposable income and a different population. Two combined income geographies have no valid rent match and remain blank. 2025 income is flagged context because of a Stats NZ error notice; headlines use the unaffected 2019–2024 rebase.

Monthly regional rents, TA rents and quarterly national dwelling cells remain separate facts. No SA2-to-region lookup has been invented; small-area data is retained in the raw snapshot. The map uses pinned 2023 jurisdiction boundaries including coastal waters. Descriptive findings do not establish policy effects.

## Repository map and authoring

`src/` contains typed production functions; `sql/` contains T-SQL and independent DuckDB SQL; `tests/` verifies contracts and schema references; `notebooks/` contains read-only exploration; `reports/` holds measured evidence; `outputs/project2/` holds shareable artefacts. `scripts/acquire_baseline.py` and related discovery scripts are explicit source-maintenance tools; changing releases requires reviewing licences, schemas, hashes and reference values before repinning.

The XLSX is authored with the Codex bundled `@oai/artifact-tool` library, not Python spreadsheet writers. Optional authoring: make that library available to Node, then run `node scripts/build_interview_workbook.mjs`. The script recalculates, exports, reopens and renders all six sheets. Ordinary reviewers need only Excel (or a compatible reader) to use the supplied workbook. `scripts/verify_delivery.py` independently checks every saved worksheet cell against canonical JSON and checks PDF text.

Code is MIT licensed. Third-party data and Microsoft schemas retain their own terms: see [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md). This is an AI-assisted educational portfolio; no employer impact, deployment or native verification is implied.
