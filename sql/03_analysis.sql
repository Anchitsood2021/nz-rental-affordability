-- T-SQL: no SUM/AVG of published rent medians or geometric means.
SELECT r.region_name,f.geometric_rent,f.median_rent,f.rent_yoy,f.lodged_bonds
FROM dbo.fact_rent f JOIN dbo.dim_region r ON r.region_key=f.region_key
WHERE f.month_key=202609 ORDER BY r.region_key;

-- Exact geography/year match. Missing grouped geographies remain NULL.
SELECT i.[year],g.income_geo_name,i.median_gross_income,r.geometric_rent,
       52.0*r.geometric_rent/NULLIF(i.median_gross_income,0) AS indicative_ratio
FROM dbo.fact_income i
JOIN dbo.dim_income_geo g ON i.income_geo=g.income_geo
LEFT JOIN dbo.fact_rent r ON r.region_key=g.matched_region_key AND r.month_key=i.[year]*100+6
WHERE i.[year]<=2024 ORDER BY i.[year],i.income_geo;

-- Null-safe quarterly real growth in September 2026 NZD.
SELECT f.month_key,f.region_key,f.geometric_rent*base.cpi_index/c.cpi_index AS real_rent_sep2026,
       (1+f.rent_yoy)/(c.cpi_index/p.cpi_index)-1 AS real_rent_yoy
FROM dbo.fact_rent f
JOIN dbo.dim_month d ON d.month_key=f.month_key AND d.month_number%3=0
JOIN dbo.dim_quarter c ON c.quarter_key=d.quarter_key
LEFT JOIN dbo.dim_quarter p ON p.quarter_key=c.quarter_key-10
CROSS JOIN (SELECT cpi_index FROM dbo.dim_quarter WHERE quarter_key=20263) base;
