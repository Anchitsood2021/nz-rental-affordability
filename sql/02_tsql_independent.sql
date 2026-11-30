-- Executed against the dedicated, ownership-checked Project 2 database.
CREATE OR ALTER VIEW dbo.vw_independent_rent AS
WITH raw_clean AS (
  SELECT TRY_CONVERT(date,[Time Frame],23) AS month_date,
         CASE WHEN TRIM([Location Id])='-99' THEN 0 ELSE TRY_CONVERT(int,TRIM([Location Id])) END AS region_key,
         TRY_CONVERT(float,REPLACE([Geometric Mean Rent],',','')) AS geometric_rent,
         TRY_CONVERT(float,REPLACE([Median Rent],',','')) AS median_rent,
         TRY_CONVERT(bigint,REPLACE([Lodged Bonds],',','')) AS lodged_bonds
  FROM dbo.stg_rent_region
)
SELECT c.month_date,c.region_key,c.geometric_rent,c.median_rent,c.lodged_bonds,
       c.geometric_rent/NULLIF(p.geometric_rent,0)-1 AS rent_yoy
FROM raw_clean c
LEFT JOIN raw_clean p ON c.region_key=p.region_key AND p.month_date=DATEADD(year,-1,c.month_date)
 AND p.month_date>='20190101'
WHERE c.month_date>='20190101' AND c.month_date<='20260901' AND c.region_key>=0;
