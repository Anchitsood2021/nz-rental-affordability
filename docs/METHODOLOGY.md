# Methodology and analytical decisions

## Question, population and vintages

Compare published New Zealand new-tenancy rental conditions from January 2019 through September 2026, with an Auckland focus. Seven official payloads are pinned in config/sources.json and data/source_snapshot.zip. The monthly regional/TA and quarterly dwelling files are MBIE's November 2026 release. CPI uses Stats NZ's September 2026 index-number CSV, series CPIQ.SE9A. Main income/housing results use the rebased 2019–2024 HES tables. The 2025 release is retained only as flagged context under its published error notice.

Tenancy bond statistics do not represent every existing tenancy or all household housing costs. Published rent levels reflect the mix of new tenancies, not constant-quality properties. Recent data can be revised. Counts are rounded to base three and small cells suppressed. The source warning about one-bedroom classification remains relevant to dwelling analysis.

## Ingestion and grain

Read strings first to preserve literal NA geography, comma-formatted counts and NULL markers. Monthly dates parse as ISO; detailed quarters parse as dd/mm/yyyy. Known suppressed/missing tokens stay null; unknown numeric tokens raise an error. Source files must match SHA-256 before analysis.

Regional FactRent: 1,581 rows = 93 months × (16 regions + published national total). Unknown geography is excluded with counts. FactTa: 6,053 published rows across 66 TA codes; absent rows are not filled. Whole TAs are not assigned to regions because boundaries can cross regional boundaries. FactDwelling: 1,110 published NATIONAL quarter/type/bedroom cells; ALL margins overlap detail. The raw SA2-2019 cells remain available, but no unverified geographic crosswalk is used. This is a documented narrowing of the possible small-area extension, not a claim of completed Auckland SA2 analysis.

The 2023 regional map keys match the 16 rental regional codes. Generalised jurisdiction polygons include coastal waters. Matching codes supports thematic display; it does not prove there were no within-code boundary changes during all historical years, and geometry is not used to calculate population or land-area denominators.

## Measures

- Weekly rent: the provider's geometric mean for one geography and period. Median and quartiles remain separate published statistics. No sums or averages of medians/geometric means are described as pooled rent statistics.
- Nominal YoY: `rent(month,region) / rent(same month prior year,region) - 1`. A calendar-key join handles missing periods. The first analysis year is blank because prior periods are outside the chosen model window.
- New bonds: the source count for one geography/period. Active bonds are a stock and are never summed over months. Separately rounded regional values need not sum exactly to national figures.
- Real quarter-end rent: `geometric rent × CPI_2026Q3 / CPI_current_quarter`. Use March, June, September and December monthly rents only. This is quarter-END rent, not the quarterly average rent. National all-groups CPI is a general-price deflator, not a regional cost-of-living or quality adjustment.
- Real YoY: `(1 + nominal YoY) / (CPI_current / CPI_prior_year) - 1`. September 2026 base ensures current real and nominal values coincide.
- Indicative affordability: `52 × June weekly geometric-mean rent / median annual gross HOUSEHOLD income`. National history is available for 2019–2024; regional median gross income is published for the latest table year (2024 in the rebase). Therefore regional main comparisons are 2024 only. No individual, disposable or equivalised income is substituted in this formula.
- Official housing-cost ratio: average housing costs / average disposable household income, all households, from HES Table 11 M003. Its denominator and population differ from the indicative benchmark.
- Official national burden: Table 10 P003/D002B, proportion of non-owner households spending ≥30% of disposable income on housing. Non-owner includes rent-free households. Nested thresholds are not summed.

Income codes R005 (Gisborne/Hawke's Bay) and R009 (Tasman/Nelson/Marlborough/West Coast) have no matching combined rental statistic. Their benchmark rents/ratios are NULL. Household medians are not disaggregated and component rental medians are not pooled. Source confidence bounds and reliability flags are retained with their original labels; they are not newly calculated 95% intervals for the benchmark.

Long-term residential rent is GST-exempt. All amounts are NZD. Presentation dates use dd/mm/yyyy; storage uses ISO. An April–March fiscal label is supplied as a learning dimension only; income remains year ended June.

## Statistical comparison

The implemented comparison takes `d_t = log(Auckland_t / Canterbury_t) - log(Auckland_t-1 / Canterbury_t-1)` for 92 matched monthly changes. Fit an intercept-only OLS model to d_t. Use statsmodels HAC covariance with maxlags=12, finite-sample correction and a normal-reference 95% interval. Report `exp(12 × intercept) - 1` and transform interval endpoints the same way. The null is zero average log-growth difference. This is an annualised RELATIVE growth factor, not a subtraction of annual percentage-point growth rates.

The point estimate is −2.56%; 95% interval −5.73% to +0.72%; p=0.125. A six-lag sensitivity leaves the mean unchanged, with interval −7.89% to +3.09% and p=0.368. Both include zero. Do not claim equality, a causal effect or a forecast. First-differencing avoids a naive regression of trending levels, but serial dependence, seasonality, evolving composition, finite sample size and public-aggregate coverage still limit inference. Lag choices are transparent and not tuned to reach significance. No predictive model or machine-learning performance claim is made.

## Validation and acceptance

DuckDB and native T-SQL independently parse regional source strings and reconcile all 1,581 rows. Both recompute benchmark and CPI formulas from clean component tables (31 and 527 rows respectively); those formula checks share ingestion and are not fully independent-source validation. Tests cover uniqueness, referential integrity, exact map keys, period alignment, suppression, expected source values, known analytical effects and the PBIR no-pages regression. Repeated runs compare all processed CSV hashes.

Static PBIR schemas, field references and page metadata are checked. DAX execution, custom-map rendering, interactions, RLS and accessibility require native user verification. USER-VERIFIED identifies who must execute them; their initial result is PENDING. No Power BI screenshots are fabricated.

## Sources

[MBIE rental notes](https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/), [CPI release](https://www.stats.govt.nz/information-releases/consumers-price-index-september-2026-quarter/), [HES rebase](https://www.stats.govt.nz/methods/household-economic-survey-population-rebase-year-ended-june-2019-to-2024/), [2025 error notice](https://www.stats.govt.nz/reports/error-notification-for-household-income-and-living-survey-hils-data-for-year-ended-june-2025/), [regional geography](https://datafinder.stats.govt.nz/layer/111182-regional-council-2023-generalised/), [IRD rental GST](https://www.ird.govt.nz/property/renting-out-residential-property/gst-and-renting-out-residential-property). Exact download URLs, hashes and licences are in config/sources.json.
