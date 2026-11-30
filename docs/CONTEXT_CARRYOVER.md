# Context carryover — Project 2

## User and scope

The user is building five NZ data analyst/data science portfolio projects, prioritising Auckland. SQL Server can be installed and is available as .\SQLEXPRESS. Study capacity is approximately 20–25 hours per week. Project 1 was accepted on explicit row-count confirmations plus the user's instruction to consider the remaining checks passed. Do not reopen Project 1 checks without a new issue.

The user approved Project 2 with GO and explicitly prohibited desktop control. Work has used files, commands, public data and static rendering only. No CUA/browser desktop control, Power BI automation, remote publication, messages to others or Project 3 work has occurred.

## Project 2 result

Folder: `nz-rental-affordability` within the shared Data Analyst and Data Science Projects workspace. Native entry point: `powerbi/NZRental.pbip`. SQL database: `NZRentalPortfolioP2`, protected by a project ownership marker. Portable default is CSV plus DuckDB. `run_pipeline.py` reproduces the seven-source pinned baseline; `--sqlserver` also rebuilds and verifies the dedicated native database.

Rents: January 2019–September 2026. Main income: rebased 2019–2024, regional comparison 2024. 2025 is flagged context only. Sixteen analytic tables, six report pages (four visible), 41 visuals. The workbook has 66 answered questions, 12 coding exercises, six cases and three truthful STAR outlines; the study PDF is 36 pages, stakeholder brief one page.

Verified: 49 tests; DuckDB and SQL Server agreement on 1,581 rental, 31 benchmark and 527 real-rent rows; 16 identical processed-table hashes across repeat and isolated builds; 988 workbook cells matched; PDF content/readability reviewed; four SQL and four Python study exercises executed. Review docs/VERIFICATION.md and reports/*.json for evidence and limits.

Native Power BI has **34 USER-VERIFIED checks**, accepted by the user on 30/11/2026. The user explicitly confirmed refresh, national Weekly Rent NZ$571 and the first ten table counts through DimIncomeGeo, then instructed that all tests be assumed passed. The CSV and reports/user_acceptance.json distinguish explicit observations from assumed acceptance. Do not claim the assistant executed native checks or that unreported individual observations exist. No native screenshots are supplied.

## Values and interpretation

National September 2026 geometric-mean rent NZ$571; Auckland NZ$619, median NZ$640, nominal YoY −0.32%, real YoY −3.89%, lodged bonds 4,653. Canterbury geometric mean NZ$536, nominal YoY 3.88%. Auckland 2024 indicative benchmark 27.00%; NZ 28.45%. National non-owner survey burden share 46.3%, a different population/denominator.

Never average published medians into a new median, mix national totals with region totals, disaggregate combined income geographies, or call the benchmark hardship prevalence. National dwelling cells are modelled; raw SA2-2019 detail is retained but no unverified Auckland crosswalk is used. The map uses 2023 jurisdiction boundaries including coastal waters. The HAC growth-gap interval includes zero and is not causal.

## Continue safely

Normal reruns preserve existing report edits and user-verification records, updating only the local data-folder parameter. Use BUILD_GUIDE.md to walk the user through one check at a time. The expected first view is NZ$571 national or NZ$619 on Auckland focus. If a native issue is reported, inspect the actual report files and evidence; do not silently recreate unrelated user changes. Keep definition/version.json at 2.0.0, distinct from wrapper 4.0.

The SQL loader avoids memory-heavy automatic schema reflection. The corrected L02 study query uses 1.0 times the numerator to prevent SQL Server integer division. Run heavy verification sequentially on this laptop. Do not change operating-system memory settings or close user applications automatically.

The user has authorised moving to **Project 3**, after uploading the full Project 1 and Project 2 files to public GitHub repositories under **Anchitsood2021**. Use only the user's Git author/committer identity and no co-author trailers; retain third-party licence attribution. GitHub authentication and publication must be verified before saying upload succeeded. The original workflow still calls for a researched Project 3 plan at Checkpoint A before its GO build checkpoint. The Project 2 release ZIP/checksum and individual workbook/PDF artefacts are under outputs/project2/.
