# Data dictionary

All processed CSVs are UTF-8 with a header. Empty numeric cells mean NULL, never zero. No person-level information is supplied.

## DimMonth (dim_month.csv)

Rows: 93. Key: `month_key`. Source: Project-generated dimension from source codes or calendar; security identities are fictional.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| month_key | int32 | Calendar month key YYYYMM; quarterly facts use their quarter-end month. | 201901 |
| date | datetime64[ns] | First calendar day of the month; ISO storage, dd/mm/yyyy display. | 2019-01-01 00:00:00 |
| year_month | object | Sortable YYYY-MM display label. | 2019-01 |
| year | int32 | Calendar year, or year ended June for income/housing facts. | 2019 |
| month_number | int32 | Calendar month 1–12. | 1 |
| quarter | int32 | Calendar quarter 1–4. | 1 |
| quarter_key | int32 | Calendar quarter key YYYYQ. | 20191 |
| nz_fiscal_year_end | int64 | Year in which the April–March NZ financial year ends; not the income reporting year. | 2019 |

## DimRegion (dim_region.csv)

Rows: 17. Key: `region_key`. Source: Project-generated dimension from source codes or calendar; security identities are fictional.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| region_key | int64 | Published MBIE region code; 0 is the separately published New Zealand total, not an actual region. | 0 |
| region_name | object | Display name; macrons retained; source code is the join key. | New Zealand |
| map_code | object | Two-digit Stats NZ regional key, or NZ for the unmapped national total. | NZ |
| scope | object | Region versus National; use Region only for the choropleth. | National |

## FactRent (fact_rent.csv)

Rows: 1,581. Key: `month_key, region_key`. Source: MBIE / Tenancy Services November 2026 release; source metric definitions retained.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| month_key | int32 | Calendar month key YYYYMM; quarterly facts use their quarter-end month. | 201901 |
| region_key | int64 | Published MBIE region code; 0 is the separately published New Zealand total, not an actual region. | 0 |
| lodged_bonds | int64 | Published new bond count, randomly rounded to base 3; quarterly dwelling cells cover the quarter. | 15417 |
| active_bonds | int64 | Published active bond stock; not additive across time. | 376197 |
| closed_bonds | int64 | Published closed bond count for the period, rounded to base 3. | 13707 |
| median_rent | int64 | Published weekly rent median in NZD; non-additive across cells or periods. | 450 |
| geometric_rent | int64 | Published weekly geometric-mean new-tenancy rent in NZD; in affordability, June rent at matched geography. | 439 |
| upper_quartile | int64 | Published weekly upper-quartile rent in NZD; non-additive. | 600 |
| lower_quartile | int64 | Published weekly lower-quartile rent in NZD; non-additive. | 340 |
| log_std_dev | float64 | Published standard deviation of log weekly rent; unitless; not a standard error of the mean. | 0.46 |
| prior_year_rent | float64 | Same geographic key and calendar month one year earlier within the analysis window; NZD/week. | 439.0 |
| rent_yoy | float64 | Geometric rent / prior-year geometric rent - 1; decimal proportion; first analysis year NULL. | 0.06150341685649208 |

## DimTa (dim_ta.csv)

Rows: 66. Key: `ta_key`. Source: Project-generated dimension from source codes or calendar; security identities are fictional.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| ta_key | int64 | Published territorial-authority code; not mapped wholesale to a region. | 1 |
| ta_name | object | Provider territorial-authority display name. | Far North District |

## FactTa (fact_ta.csv)

Rows: 6,053. Key: `month_key, ta_key`. Source: MBIE / Tenancy Services November 2026 release; source metric definitions retained.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| month_key | int32 | Calendar month key YYYYMM; quarterly facts use their quarter-end month. | 201901 |
| ta_key | int64 | Published territorial-authority code; not mapped wholesale to a region. | 1 |
| lodged_bonds | int64 | Published new bond count, randomly rounded to base 3; quarterly dwelling cells cover the quarter. | 72 |
| active_bonds | int64 | Published active bond stock; not additive across time. | 2748 |
| closed_bonds | int64 | Published closed bond count for the period, rounded to base 3. | 81 |
| median_rent | int64 | Published weekly rent median in NZD; non-additive across cells or periods. | 330 |
| geometric_rent | int64 | Published weekly geometric-mean new-tenancy rent in NZD; in affordability, June rent at matched geography. | 337 |
| upper_quartile | int64 | Published weekly upper-quartile rent in NZD; non-additive. | 395 |
| lower_quartile | int64 | Published weekly lower-quartile rent in NZD; non-additive. | 280 |
| log_std_dev | float64 | Published standard deviation of log weekly rent; unitless; not a standard error of the mean. | 0.32 |
| prior_year_rent | float64 | Same geographic key and calendar month one year earlier within the analysis window; NZD/week. | 337.0 |
| rent_yoy | float64 | Geometric rent / prior-year geometric rent - 1; decimal proportion; first analysis year NULL. | 0.05637982195845703 |

## DimQuarter (dim_quarter.csv)

Rows: 31. Key: `quarter_key`. Source: Stats NZ CPI September 2026 release; real-rent fact also uses MBIE quarter-end monthly rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| quarter_key | int64 | Calendar quarter key YYYYQ. | 20191 |
| cpi_index | float64 | CPIQ.SE9A, national all-groups CPI index; original provider index base retained. | 1026.0 |

## FactRealRent (fact_real_rent.csv)

Rows: 527. Key: `month_key, region_key`. Source: Stats NZ CPI September 2026 release; real-rent fact also uses MBIE quarter-end monthly rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| month_key | int32 | Calendar month key YYYYMM; quarterly facts use their quarter-end month. | 201903 |
| region_key | int64 | Published MBIE region code; 0 is the separately published New Zealand total, not an actual region. | 0 |
| quarter_key | int32 | Calendar quarter key YYYYQ. | 20191 |
| real_rent_sep2026 | float64 | Quarter-end geometric rent × CPI September 2026 / contemporaneous CPI; September 2026 NZD/week. | 584.0 |
| real_rent_yoy | float64 | Nominal rent growth factor / national CPI growth factor - 1; decimal proportion. | 0.03095213292358978 |

## DimDwelling (dim_dwelling.csv)

Rows: 58. Key: `cell_key`. Source: Project-generated dimension from source codes or calendar; security identities are fictional.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| cell_key | object | Published national dwelling type + bedroom label; ALL margins overlap detail and must not be summed. | ALL / 0 |
| dwelling_type | object | Provider dwelling class, including ALL margin. | ALL |
| bedrooms | object | Provider bedroom label retained as text (including ALL, NA and 5+). | 0 |

## FactDwelling (fact_dwelling.csv)

Rows: 1,110. Key: `month_key, cell_key`. Source: MBIE / Tenancy Services November 2026 release; source metric definitions retained.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| month_key | int32 | Calendar month key YYYYMM; quarterly facts use their quarter-end month. | 202003 |
| cell_key | object | Published national dwelling type + bedroom label; ALL margins overlap detail and must not be summed. | ALL / 1 |
| lodged_bonds | int64 | Published new bond count, randomly rounded to base 3; quarterly dwelling cells cover the quarter. | 8562 |
| active_bonds | int64 | Published active bond stock; not additive across time. | 52146 |
| closed_bonds | int64 | Published closed bond count for the period, rounded to base 3. | 6996 |
| median_rent | float64 | Published weekly rent median in NZD; non-additive across cells or periods. | 310.0 |
| geometric_rent | float64 | Published weekly geometric-mean new-tenancy rent in NZD; in affordability, June rent at matched geography. | 303.0 |
| upper_quartile | float64 | Published weekly upper-quartile rent in NZD; non-additive. | 410.0 |
| lower_quartile | float64 | Published weekly lower-quartile rent in NZD; non-additive. | 230.0 |
| log_std_dev | float64 | Published standard deviation of log weekly rent; unitless; not a standard error of the mean. | 0.4207 |
| suppressed_rent | int64 | 1 if the selected source cell's geometric rent is missing, otherwise 0. Baseline national subset has no suppressed rent cells. | 0 |

## DimIncomeGeo (dim_income_geo.csv)

Rows: 13. Key: `income_geo`. Source: Stats NZ HES 2019–2024 population rebase; 2025 release only where explicitly labelled; affordability also uses MBIE June rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| income_geo | object | Published survey geography code R001–R013; two groups span multiple rental regions. | R001 |
| income_geo_name | object | Published income geography display label; combined groups remain combined. | Northland |
| matched_region_key | float64 | Exact rental-region match only; NULL for R005 and R009; national maps to 0. | 1.0 |

## FactIncome (fact_income.csv)

Rows: 31. Key: `year, income_geo`. Source: Stats NZ HES 2019–2024 population rebase; 2025 release only where explicitly labelled; affordability also uses MBIE June rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| year | int64 | Calendar year, or year ended June for income/housing facts. | 2019 |
| income_geo | object | Published survey geography code R001–R013; two groups span multiple rental regions. | R013 |
| median_gross_income | float64 | Median annual gross household income in nominal NZD, year ended June; not individual or equivalised income. | 79979.0 |
| source_lower_bound | float64 | Published lower confidence bound for the income estimate; source label retained without asserting a new confidence level. | 78917.0 |
| source_upper_bound | float64 | Published upper confidence bound for the income estimate; source label retained. | 81041.0 |
| status | object | Rebased 2019–2024 main baseline or 2025 error-notice context only. | Rebased 2019-2024 |

## FactAffordability (fact_affordability.csv)

Rows: 31. Key: `year, income_geo`. Source: Stats NZ HES 2019–2024 population rebase; 2025 release only where explicitly labelled; affordability also uses MBIE June rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| year | int64 | Calendar year, or year ended June for income/housing facts. | 2019 |
| income_geo | object | Published survey geography code R001–R013; two groups span multiple rental regions. | R013 |
| geometric_rent | float64 | Published weekly geometric-mean new-tenancy rent in NZD; in affordability, June rent at matched geography. | 438.0 |
| median_gross_income | float64 | Median annual gross household income in nominal NZD, year ended June; not individual or equivalised income. | 79979.0 |
| indicative_ratio | float64 | 52 × June geometric rent / median annual gross household income; decimal proportion, not a hardship prevalence. | 0.28477475337276037 |
| unmatched_group | int64 | 1 for combined income geographies without a matching published rent statistic; benchmark stays NULL. | 0 |
| status | object | Rebased 2019–2024 main baseline or 2025 error-notice context only. | Rebased 2019-2024 |

## FactHousingCost (fact_housing_cost.csv)

Rows: 78. Key: `year, income_geo`. Source: Stats NZ HES 2019–2024 population rebase; 2025 release only where explicitly labelled; affordability also uses MBIE June rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| year | int64 | Calendar year, or year ended June for income/housing facts. | 2019 |
| income_geo | object | Published survey geography code R001–R013; two groups span multiple rental regions. | R001 |
| housing_cost_ratio | float64 | Official average annual housing costs / average disposable household income, all households; decimal proportion. | 0.188 |
| source_flag | object | Provider reliability/suppression flag retained verbatim; empty means no supplied flag, not proof of zero uncertainty. |  |

## FactBurden (fact_burden.csv)

Rows: 6. Key: `year`. Source: Stats NZ HES 2019–2024 population rebase; 2025 release only where explicitly labelled; affordability also uses MBIE June rents.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| year | int64 | Calendar year, or year ended June for income/housing facts. | 2019 |
| nonowner_ge30_share | float64 | National proportion of non-owner households spending ≥30% of disposable income on housing; includes rent-free households. | 0.436 |

## DimYear (dim_year.csv)

Rows: 7. Key: `year`. Source: Project-generated dimension from source codes or calendar; security identities are fictional.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| year | int64 | Calendar year, or year ended June for income/housing facts. | 2019 |

## SecurityUserRegion (security_user_region.csv)

Rows: 18. Key: `user_upn, region_key`. Source: Project-generated dimension from source codes or calendar; security identities are fictional.

| Column | Type | Definition / unit | Example |
|---|---|---|---|
| user_upn | object | Fictional example.invalid identity for the RLS learning example; no real user credentials. | auckland.analyst@example.invalid |
| region_key | int64 | Published MBIE region code; 0 is the separately published New Zealand total, not an actual region. | 2 |
