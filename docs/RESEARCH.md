# Project 2 research — 30 November 2026

This is the historical Checkpoint A research record, written before implementation. Statements below such as "not yet profiled" describe that stage. The subsequent implemented baseline and executed checks are documented in METHODOLOGY.md and VERIFICATION.md. Project 1 acceptance is recorded separately in `nz-retail-customer-analytics-repaired/reports/user_acceptance.json`.

## Job-market check

This is a purposive sample of accessible advertisements, not a count of the whole Auckland market. Relative posting dates differ between cached search results and detail pages; the date above is the access date. No applications or employer messages were sent.

| Advertisement | Evidence relevant to this portfolio | Project 2 demonstration |
|---|---|---|
| [Intercoll / DebtManagers — Associate BI Analyst, Avondale](https://nz.seek.com/job/96075523) | SQL, Excel, BI exposure, recurring reconciliation, checking outputs, automation and explaining numbers; Python is a bonus | Repeatable public-data ingestion, independent reconciliation, a clear dashboard and brief |
| [Foodstuffs North Island — Customer Data & Reporting Analyst, Māngere](https://nz.seek.com/job/96132519) | SQL, Tableau, integrating varied data and explaining insights | Multi-source modelling and stakeholder storytelling; Power BI is our chosen platform, while the advertised role uses Tableau |
| [Intellihub — Reporting and Data Analyst, Auckland](https://nz.linkedin.com/jobs/view/reporting-and-data-analyst-at-intellihub-group-4491353735) | Power BI/Power Query/DAX, SQL, Python or R, statistical analysis, automated reporting and senior stakeholder communication | Full analyst workflow with tested measures, statistical interpretation and a decision brief |
| [Fisher & Paykel Healthcare — Associate Data Analyst, Auckland](https://nz.linkedin.com/jobs/view/associate-data-analyst-at-fisher-paykel-healthcare-4490930716) | Reporting, data quality, documentation and communication; Power BI, SQL and Python exposure advantageous | Maintainable code, a data-quality log and understandable outputs |
| [Generate Zero — Graduate Data Analyst, Auckland](https://nz.linkedin.com/jobs/view/graduate-data-analyst-at-generate-zero-4493392755) | Ingestion, mapping, validation and SQL/Python; environmental-reporting context | Provenance, mapping contracts, quality rules and reproducibility |
| [Health NZ — Analyst, Planning, Funding and Outcomes](https://jobs.govt.nz/jobs/All-Locations/HNZ-1954132) | SQL Server, BI models, Power BI, data integrity and communicating defensible findings; advertised across NZ, closing 3 December 2026 | T-SQL modelling, controlled releases and explaining caveats; experience level is a stretch benchmark |

In this sample, the recurring themes are SQL, reliable transformations, BI modelling, automation, and communication. Industries include financial operations, retail, metering/energy, healthcare and sustainability. This supports the existing Python + T-SQL + Power BI stack; it does not establish that every NZ employer uses Microsoft tools.

[SEEK Auckland search](https://nz.seek.com/data-analyst-jobs/in-All-Auckland), LinkedIn and government postings were examined. [Trade Me's Auckland analyst listings](https://www.trademe.co.nz/a/jobs/it/business-systems-analysts/auckland/search) were also checked. The particular Woolworths technical listing found in search redirected to a category page when opened, so it is excluded from the active-ad sample. The Pacific Health role with a 29 November closing date is also excluded from the current sample.

## Source register and feasibility

| Source | Version, frequency and size | Licence and verification |
|---|---|---|
| [Tenancy Services rental bond data](https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/) | November 2026 release: monthly regional and TA history to September 2026; regional download verified at 638,043 bytes, 7,272 records and 11 columns; TA advertised as 2.3 MB. Dwelling detail advertised as 12 MB, quarterly updates | CC BY 3.0 NZ; attribute MBIE. Regional CSV fetched and profiled; other asset URLs located, not yet parsed |
| [Stats NZ CPI, September 2026 quarter](https://www.stats.govt.nz/information-releases/consumers-price-index-september-2026-quarter/) | Quarterly; index-number CSV advertised as 2.8 MB, Infoshare CSV 181 KB | [Stats NZ CC BY 4.0 policy](https://www.stats.govt.nz/about-us/copyright/). Release and advertised formats verified; binary download not yet profiled |
| [Stats NZ household income and housing costs, June 2025 year](https://www.stats.govt.nz/information-releases/household-income-and-housing-cost-statistics-year-ended-june-2025/) | Annual; revised earlier years included; CSV ZIP advertised as 81 KB, workbook 151 KB | Stats NZ CC BY 4.0. Release/format verified; source's current correction notice governs use |
| [Stats NZ Regional Council 2023 generalised](https://datafinder.stats.govt.nz/layer/111182-regional-council-2023-generalised/) | Frozen 2023 geography, 17 polygon features: 16 regions plus code 99 for area outside region. Export bytes depend on format | Layer explicitly states CC BY 4.0. Metadata verified; export and geometry reconciliation are build tasks |

Stats NZ data attribution will use its published wording and include transformations and release dates. A source-file digest and licence record will accompany every downloaded payload. A small legally redistributable sample will run locally; a pinned complete snapshot will support reproducibility, with fresh downloads as an explicit option.

### Source-specific handling

Rental figures describe private bonds by tenancy start date. Recent periods can change; counts are rounded and small cells suppressed. Retain the source's one-bedroom classification warning. The inspected regional CSV has `ALL` and `NA` in addition to 16 regions, formatted counts containing commas, and extra line endings. National totals must not be added to regional totals. Preserve the distinction between geometric mean, median and quartiles. [Tenancy Services source notes](https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/).

The [29 September 2026 HILS error notice](https://www.stats.govt.nz/reports/error-notification-for-household-income-and-living-survey-hils-data-for-year-ended-june-2025/) says qualification-related errors affect the June 2025 estimates, with smaller consequences for other income statistics; earlier years are unaffected. Most non-qualification results remain usable, but full corrected figures are scheduled for February 2027. Our conservative design uses unaffected earlier years for headline comparisons, labels any 2025 context, and excludes qualification breakdowns. This does not imply all 2025 income data is unusable.

CPI is a general-price deflator, not a replacement for the new-tenancy rent series. Use quarterly real-rent comparisons, identifying how months are aligned to quarters. Income is annual: no monthly interpolation will be presented as observed income. An indicative new-rent-to-income ratio uses matched units and published regions; official survey burden measures stay separate.

The [geography catalogue](https://datafinder.stats.govt.nz/) now publishes changed geographies rather than necessarily replacing every boundary annually. The selected 2023 map is an explicit historical display frame, not a claim to be the latest boundary. Check codes and boundary compatibility before joining historical rent data; never assign a whole split territorial authority to one region without a justified correspondence. Macrons will be retained in display names.

Long-term residential rent is [GST-exempt](https://www.ird.govt.nz/property/renting-out-residential-property/gst-and-renting-out-residential-property). The retail project's 15% GST arithmetic must not be copied into rental measures. Use NZD and dd/mm/yyyy; keep calendar quarters, June income years and any April–March financial-year views explicitly distinguished.

### Identified download links

- [Regional monthly CSV](https://www.tenancy.govt.nz/assets/Uploads/Tenancy/Rental-bond-data/detailed-monthly-region-tenancy-november-2026.csv?m=37aa6d565f752103e084f0aa5fcfdd12d43d5cc0)
- [Territorial-authority monthly CSV](https://www.tenancy.govt.nz/assets/Uploads/Tenancy/Rental-bond-data/detailed-monthly-tla-tenancy-november-2026.csv?m=b5db18eecf28e4ad8201e5a54005c172a6ca1c9f)
- [Detailed rental CSV](https://www.tenancy.govt.nz/assets/Uploads/Tenancy/Rental-bond-data/detailed-quarterly-tenancy-q1-2020q3-november-2026.csv?m=4f3640efeb5e0f8924dafa8604038ff73268f643)

The Stats NZ landing pages expose download metadata in search, while a simple HTML fetch did not expose file links. Asset resolution and exact income table/geography inspection are the first build feasibility checks. No direct asset path has been guessed. If a current export is inaccessible, use a documented official archived release or mark the affected comparison unavailable rather than fabricate data.

## Interview preparation

[Careers NZ's Job Hunters Workbook](https://www.careers.govt.nz/assets/EBooks/Job-Hunters-Workbook-edition-3.pdf) describes screening, interviews/tests and reference/background checks. [Robert Half NZ's SQL interview guidance](https://www.roberthalf.com/nz/en/insights/landing-job/sql) supports preparing SQL fundamentals and progressively deeper questions. The Generate Zero advertisement mentions screening questions and AI-assisted initial review, with human hiring decisions. These are source-specific examples, not a claim that every employer follows one process.

Our project-specific practice will include a recruiter pitch, a timed SQL year-on-year and missing-period task, pandas cleaning and join validation, DAX filter-context debugging, a short housing-data take-home presentation and a competency interview using three truthful STAR stories. These exercises are our preparation design; they are not represented as leaked or confirmed employer tests. The final bank will contain at least 60 questions, worked exercises and expected outputs after the real pipeline has run.

## Research execution and limits

- Source and job pages were inspected on 30 November 2026.
- The official regional CSV returned HTTP 200. Its observed period is 01/02/1993–01/09/2026, including 18 location labels across 404 months. This is a source profile, not a cleaned modelling row count.
- The initial local HTTP request was blocked by sandbox DNS; the authorised public-data request succeeded. No desktop automation was used.
- No Project 2 KPI results, cleaned datasets, statistical tests or report rendering are claimed yet. Native Desktop/Service checks will have exact steps and separate user verification evidence.
