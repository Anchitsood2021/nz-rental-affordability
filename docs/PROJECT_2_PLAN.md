# Project 2 — NZ Rental Market & Housing Affordability Insights

**Checkpoint A · 30 November 2026 · Data Analyst · Auckland priority**

Project 1 is accepted on the user's confirmation. The user approved this scope with **GO** on 30 November 2026. This is the preserved planning record; implementation evidence is in VERIFICATION.md. No desktop control is required.

**Business problem and stakeholder.** An Auckland housing-policy or community-housing analyst needs to explain where new-tenancy rents are rising, whether increases exceed general inflation, and how rental costs compare with household income. Deliver a reproducible national comparison with an Auckland focus and a one-page decision brief.

**Questions and measures.** Compare published weekly rent, year-on-year rent growth, CPI-adjusted rent growth, new bond activity and the Auckland premium over selected peers. Show official housing-cost-to-income statistics alongside a separately labelled indicative new-rent-to-household-income benchmark. Its definition is 52 × June weekly geometric-mean rent ÷ median annual gross household income, at matching published geography and year. It is not the proportion of households in hardship. Never substitute individual or equivalised income for household gross income. A pre-specified Auckland–Canterbury rent-trend comparison will report an effect size and uncertainty that accounts for related observations across months; it will not claim causation.

**Data and coverage.** Use [Tenancy Services](https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/) monthly regional/territorial files and detailed dwelling data; [Stats NZ CPI](https://www.stats.govt.nz/information-releases/consumers-price-index-september-2026-quarter/); [household income and housing costs](https://www.stats.govt.nz/information-releases/household-income-and-housing-cost-statistics-year-ended-june-2025/); and [Stats NZ regional boundaries](https://datafinder.stats.govt.nz/layer/111182-regional-council-2023-generalised/). Rent trends start in 2019 and extend to the latest complete source period. Use unaffected 2019–2024 income observations for the main annual comparison; show 2025 only with the [published correction notice](https://www.stats.govt.nz/reports/error-notification-for-household-income-and-living-survey-hils-data-for-year-ended-june-2025/) and sensitivity context. Keep each source's actual reporting period visible.

```mermaid
flowchart LR
    A[Official downloads and licence register] --> B[Python ingestion and validation]
    B --> C[T-SQL star schema]
    B --> D[Independent DuckDB checks]
    C --> E[Analysis and expected values]
    D --> E
    E --> F[Power BI PBIP]
    E --> G[Stakeholder brief and interview materials]
```

**Tools and learning.** Python/pandas, NumPy, SQLAlchemy, statsmodels, T-SQL, DuckDB, pytest and Power BI. Develop public-data ingestion, source versioning, geography mapping, non-additive measures, time-period alignment, uncertainty and stakeholder storytelling. Current Auckland [Intercoll](https://nz.seek.com/job/96075523) and [Intellihub](https://nz.linkedin.com/jobs/view/reporting-and-data-analyst-at-intellihub-group-4491353735) advertisements support the emphasis on SQL, BI, automation, validation and communication. All production logic belongs in `src/`; notebooks support exploration only.

```text
nz-rental-affordability/
├── README.md, run_pipeline.py, requirements.txt, LICENSE, .env.example
├── config/  data/{raw,sample,processed}/  src/  sql/  notebooks/
├── powerbi/  tests/  reports/  docs/  outputs/project2/
└── .github/workflows/ci.yml
```

**Outputs and acceptance.** Deliver national overview, Auckland/detail and affordability/limitations report pages, a map, drill-through/tooltips/bookmarks, a learning RLS example, a stakeholder brief, all required documentation and publishing/CV material, and at least 60 project-specific interview questions in Excel and PDF. One command must reproduce the pinned baseline. Python and SQL must agree on every published KPI at declared precision; joins must not multiply rows; suppression must survive transformations; repeat runs must preserve output hashes. Every source version, unmatched geography and exclusion must be logged. Supply exact native Power BI checks and expected values; only observed or user-confirmed checks are marked passed.

**Risks and controls.** New tenancies differ from all occupied rentals. Preserve suppressed values and revised vintages. Do not sum or average published medians into new medians. Keep source income regions grouped where necessary, and treat national/unknown records separately from the 16 regions. Pin map geography and test compatibility before joining. Validate report-format metadata and page discovery early, using Project 1's repaired baseline. Plan the work across three learning weeks at 20–25 hours per week; this is an estimate, not a delivery guarantee.

**Approval recorded:** GO received. The implemented regional affordability baseline is 2024; national history covers 2019–2024. National dwelling cells are modelled while unverified SA2-to-region mapping is deferred. See METHODOLOGY.md for these evidence-led scope details. Project 3 requires a separate approval after review.
