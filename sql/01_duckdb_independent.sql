-- Independent parse of provider strings, not the pandas output.
CREATE OR REPLACE VIEW raw_region_clean AS
SELECT CAST("Time Frame" AS DATE) AS month_date,
       CASE WHEN TRIM("Location Id")='-99' THEN 0 ELSE TRY_CAST(TRIM("Location Id") AS INTEGER) END AS region_key,
       TRY_CAST(REPLACE("Geometric Mean Rent", ',', '') AS DOUBLE) AS geometric_rent,
       TRY_CAST(REPLACE("Median Rent", ',', '') AS DOUBLE) AS median_rent,
       TRY_CAST(REPLACE("Lodged Bonds", ',', '') AS BIGINT) AS lodged_bonds
FROM stg_rent_region;

CREATE OR REPLACE VIEW independent_rent AS
SELECT c.month_date, c.region_key, c.geometric_rent, c.median_rent, c.lodged_bonds,
       c.geometric_rent / NULLIF(p.geometric_rent,0) - 1 AS rent_yoy
FROM raw_region_clean c
LEFT JOIN raw_region_clean p
  ON p.region_key=c.region_key AND p.month_date=c.month_date-INTERVAL '1 year'
  AND p.month_date>=DATE '2019-01-01'
WHERE c.month_date BETWEEN DATE '2019-01-01' AND DATE '2026-09-01'
  AND c.region_key>=0;
