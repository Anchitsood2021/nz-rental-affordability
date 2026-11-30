-- Reconcile every benchmark row, including clearly labelled 2025 context.
-- The stakeholder query in 03_analysis.sql intentionally restricts headlines to <=2024.
SELECT i.[year],i.income_geo,
       52.0*r.geometric_rent/NULLIF(i.median_gross_income,0) AS indicative_ratio
FROM dbo.fact_income i
JOIN dbo.dim_income_geo g ON i.income_geo=g.income_geo
LEFT JOIN dbo.fact_rent r
  ON r.region_key=g.matched_region_key AND r.month_key=i.[year]*100+6;
