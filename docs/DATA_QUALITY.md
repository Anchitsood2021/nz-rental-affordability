# Data quality

Generated from the pinned source baseline. Every missing benchmark stays missing; no statistical imputation is used.

```json
{
  "excluded": {
    "rent_region.csv: unknown geography": 93,
    "rent_ta.csv: unknown geography": 93,
    "detail: non-national cells (retained in raw)": 221506
  },
  "notes": [
    "SA2-2019 detail retained in raw; no unverified mapping or pooled small-area rent statistic. National published dwelling cells only enter the model.",
    "Income source bounds retained with their source labels; do not call these portfolio-computed 95% intervals."
  ],
  "raw_rows": {
    "rent_region.csv": 7272,
    "rent_ta.csv": 26986,
    "rent_detail.csv": 222616
  },
  "model_rows": {
    "dim_month": 93,
    "dim_region": 17,
    "fact_rent": 1581,
    "dim_ta": 66,
    "fact_ta": 6053,
    "dim_quarter": 31,
    "fact_real_rent": 527,
    "dim_dwelling": 58,
    "fact_dwelling": 1110,
    "dim_income_geo": 13,
    "fact_income": 31,
    "fact_affordability": 31,
    "fact_housing_cost": 78,
    "fact_burden": 6,
    "dim_year": 7,
    "security_user_region": 18
  },
  "suppressed_national_dwelling_rents": 0,
  "unmatched_income_benchmark_rows": 4
}
```

Checks: unique/non-null keys, referential integrity, complete regional calendar, exact map keys, non-additive measures, calendar YoY, CPI formula, parser behaviour, and independent SQL reconciliation. TA publication is sparse: 6,053 rows across 66 codes; absence is not assumed to mean zero bonds. Raw detailed suppression is retained, although the national subset's 1,110 cells has no suppressed rent values.

The regional map uses official generalised jurisdiction boundaries, which include coastal waters. It is a thematic display, not a property-boundary or land-area calculation. The common rental/Stats NZ region codes are checked; unchanged within-code boundaries over all years are not claimed.

Code 99 is excluded from the 16-region map. Unknown monthly rent geography (-1) is audited. National (-99 in source) is remapped to 0 and retained separately. Two income groups have no valid component-region rent match. Source reliability flags remain in fact_housing_cost; a blank estimate is not replaced by zero.
