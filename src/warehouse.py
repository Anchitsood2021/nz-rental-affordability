"""Independent SQL reconciliation and an ownership-protected SQL Server warehouse."""
from __future__ import annotations

import json
from typing import Any
from urllib.parse import quote_plus

import duckdb
import numpy as np
import pandas as pd

from src.utils import ROOT, config, write_json

KEYS = {"dim_month": ["month_key"], "dim_region": ["region_key"], "dim_ta": ["ta_key"],
        "dim_quarter": ["quarter_key"], "dim_dwelling": ["cell_key"], "dim_income_geo": ["income_geo"],
        "dim_year": ["year"], "fact_rent": ["month_key", "region_key"], "fact_ta": ["month_key", "ta_key"],
        "fact_real_rent": ["month_key", "region_key"], "fact_dwelling": ["month_key", "cell_key"],
        "fact_income": ["year", "income_geo"], "fact_affordability": ["year", "income_geo"],
        "fact_housing_cost": ["year", "income_geo"], "fact_burden": ["year"],
        "security_user_region": ["user_upn", "region_key"]}
RELATIONSHIPS = [(fact, "month_key", "dim_month", "month_key") for fact in ["fact_rent", "fact_ta", "fact_real_rent", "fact_dwelling"]] + [
    ("fact_rent", "region_key", "dim_region", "region_key"), ("fact_real_rent", "region_key", "dim_region", "region_key"),
    ("fact_real_rent", "quarter_key", "dim_quarter", "quarter_key"), ("fact_ta", "ta_key", "dim_ta", "ta_key"),
    ("fact_dwelling", "cell_key", "dim_dwelling", "cell_key")] + [
    (fact, "income_geo", "dim_income_geo", "income_geo") for fact in ["fact_income", "fact_affordability", "fact_housing_cost"]] + [
    (fact, "year", "dim_year", "year") for fact in ["fact_income", "fact_affordability", "fact_housing_cost", "fact_burden"]]


def assert_match(actual: pd.DataFrame, expected: pd.DataFrame, keys: list[str], values: list[str]) -> int:
    """Require the same keys and nulls, with tolerance only for floating arithmetic."""
    left, right = actual.sort_values(keys).reset_index(drop=True), expected.sort_values(keys).reset_index(drop=True)
    if len(left) != len(right) or not left[keys].astype(str).equals(right[keys].astype(str)):
        raise AssertionError(f"SQL/Python keys differ: {keys}")
    for column in values:
        np.testing.assert_allclose(left[column].to_numpy(dtype=float), right[column].to_numpy(dtype=float), atol=1e-8, rtol=1e-10, equal_nan=True)
    return len(left)


def build_duckdb(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Persist the constellation and reconcile raw-string SQL with pandas."""
    connection = duckdb.connect(str(ROOT / "data/rental.duckdb"))
    for name, table in tables.items():
        connection.register("incoming", table)
        connection.execute(f'CREATE OR REPLACE TABLE "{name}" AS SELECT * FROM incoming')
    raw = pd.read_csv(ROOT / "data/raw/rent_region.csv", dtype=str, keep_default_na=False)
    connection.register("incoming", raw)
    connection.execute("CREATE OR REPLACE TABLE stg_rent_region AS SELECT * FROM incoming")
    connection.execute((ROOT / "sql/01_duckdb_independent.sql").read_text(encoding="utf-8"))
    sql_rent = connection.execute("SELECT YEAR(month_date)*100+MONTH(month_date) AS month_key,* EXCLUDE(month_date) FROM independent_rent").df()
    n = assert_match(sql_rent, tables["fact_rent"], ["month_key", "region_key"], ["geometric_rent", "median_rent", "lodged_bonds", "rent_yoy"])
    affordability = connection.execute("""SELECT i.year,i.income_geo,52.0*r.geometric_rent/i.median_gross_income AS indicative_ratio
      FROM fact_income i JOIN dim_income_geo g USING(income_geo)
      LEFT JOIN fact_rent r ON r.region_key=g.matched_region_key AND r.month_key=i.year*100+6""").df()
    a = assert_match(affordability, tables["fact_affordability"], ["year", "income_geo"], ["indicative_ratio"])
    real = connection.execute("""SELECT f.month_key,f.region_key,f.geometric_rent*b.cpi_index/c.cpi_index AS real_rent_sep2026,
       (1+f.rent_yoy)/(c.cpi_index/p.cpi_index)-1 AS real_rent_yoy FROM fact_rent f
       JOIN dim_month d USING(month_key) JOIN dim_quarter c ON c.quarter_key=d.quarter_key
       LEFT JOIN dim_quarter p ON p.quarter_key=c.quarter_key-10
       CROSS JOIN (SELECT cpi_index FROM dim_quarter WHERE quarter_key=20263) b WHERE d.month_number%3=0""").df()
    q = assert_match(real, tables["fact_real_rent"], ["month_key", "region_key"], ["real_rent_sep2026", "real_rent_yoy"])
    expected = sql_rent.loc[sql_rent.month_key == 202609].sort_values("region_key")
    result = {"status": "PASS", "rent_rows_compared": n, "affordability_rows_compared": a, "real_rent_rows_compared": q,
              "latest_region_values": json.loads(expected.to_json(orient="records", double_precision=10))}
    write_json(ROOT / "reports/duckdb_verification.json", result)
    connection.close()
    return result


def build_sqlserver(tables: dict[str, pd.DataFrame], expected: dict[str, Any]) -> None:
    """Load only a database carrying this project's ownership marker; add PK/FK checks."""
    import pyodbc
    from sqlalchemy import create_engine, types

    cfg = config()
    database = cfg["sqlserver_database"]
    if database != "NZRentalPortfolioP2":
        raise ValueError("Only the dedicated Project 2 database is allowed")
    write_json(ROOT / "reports/sqlserver_verification.json", {"status": "RUNNING", "database": database, "server": cfg["sqlserver"]})
    drivers = [d for d in pyodbc.drivers() if d.startswith("ODBC Driver") and "SQL Server" in d]
    if not drivers:
        raise RuntimeError("Install Microsoft ODBC Driver 18 for SQL Server; CSV/DuckDB mode remains available")
    base = f"DRIVER={{{drivers[-1]}}};SERVER={cfg['sqlserver']};Trusted_Connection=yes;TrustServerCertificate=yes;"
    owner = "NZRentalPortfolioP2:2026-11-30"
    with pyodbc.connect(base + "DATABASE=master", autocommit=True) as connection:
        exists = connection.execute("SELECT DB_ID(?)", database).fetchone()[0] is not None
        if not exists:
            connection.execute(f"CREATE DATABASE [{database}]")
    with pyodbc.connect(base + f"DATABASE={database}", autocommit=True) as connection:
        if exists:
            marker = connection.execute("SELECT CAST(value AS nvarchar(200)) FROM sys.extended_properties WHERE class=0 AND name='PortfolioOwner'").fetchone()
            if marker is None or marker[0] != owner:
                raise RuntimeError("Existing database is not owned by Project 2; refusing all writes")
        else:
            connection.execute("EXEC sys.sp_addextendedproperty @name=N'PortfolioOwner', @value=?", owner)
        for fact, key, dim, _ in RELATIONSHIPS:
            name = f"FK_{fact}_{key}"
            connection.execute(f"IF EXISTS(SELECT 1 FROM sys.foreign_keys WHERE name='{name}') ALTER TABLE dbo.[{fact}] DROP CONSTRAINT [{name}]")
    engine = create_engine("mssql+pyodbc:///?odbc_connect=" + quote_plus(base + f"DATABASE={database}"), fast_executemany=True)
    raw = pd.read_csv(ROOT / "data/raw/rent_region.csv", dtype=str, keep_default_na=False)
    ddl = ["-- Generated schema for the dedicated NZRentalPortfolioP2 database; loader checks ownership first."]
    for name, table in {**tables, "stg_rent_region": raw}.items():
        dtype = {}
        definitions = []
        for column in table:
            series = table[column]
            if pd.api.types.is_datetime64_any_dtype(series):
                data_type, sql_type = types.Date(), "date"
            elif pd.api.types.is_integer_dtype(series):
                data_type, sql_type = types.BigInteger(), "bigint"
            elif pd.api.types.is_numeric_dtype(series):
                data_type, sql_type = types.Float(), "float"
            else:
                data_type, sql_type = types.NVARCHAR(200), "nvarchar(200)"
            dtype[column] = data_type
            required = column in KEYS.get(name, [])
            definitions.append(f"[{column}] {sql_type}" + (" NOT NULL" if required else " NULL"))
        # Only known project tables in the ownership-checked database are replaced.
        # Avoid pandas' replace-mode schema reflection: it can request excessive
        # SQL Server memory even for this small dataset on a constrained laptop.
        with engine.begin() as connection:
            connection.exec_driver_sql(f"IF OBJECT_ID(N'dbo.{name}',N'U') IS NOT NULL DROP TABLE dbo.[{name}]")
        table.to_sql(name, engine, schema="dbo", if_exists="fail", index=False, dtype=dtype, chunksize=1000)
        ddl.append(f"CREATE TABLE dbo.[{name}] (" + ",\n".join(definitions) + ");")
        if name in KEYS:
            with engine.begin() as connection:
                # pandas creates nullable columns; make each PK column NOT NULL before adding its key.
                for column in KEYS[name]:
                    sql_type = "bigint" if pd.api.types.is_integer_dtype(table[column]) else "nvarchar(200)"
                    connection.exec_driver_sql(f"ALTER TABLE dbo.[{name}] ALTER COLUMN [{column}] {sql_type} NOT NULL")
                command = f"ALTER TABLE dbo.[{name}] ADD CONSTRAINT [PK_{name}] PRIMARY KEY (" + ",".join(f"[{k}]" for k in KEYS[name]) + ")"
                connection.exec_driver_sql(command)
                ddl.append(command + ";")
    with engine.begin() as connection:
        for fact, key, dim, target in RELATIONSHIPS:
            command = f"ALTER TABLE dbo.[{fact}] ADD CONSTRAINT [FK_{fact}_{key}] FOREIGN KEY ([{key}]) REFERENCES dbo.[{dim}] ([{target}])"
            connection.exec_driver_sql(command)
            ddl.append(command + ";")
        connection.exec_driver_sql((ROOT / "sql/02_tsql_independent.sql").read_text(encoding="utf-8"))
    check = pd.read_sql("SELECT YEAR(month_date)*100+MONTH(month_date) AS month_key,region_key,geometric_rent,median_rent,lodged_bonds,rent_yoy FROM dbo.vw_independent_rent", engine)
    count = assert_match(check, tables["fact_rent"], ["month_key", "region_key"], ["geometric_rent", "median_rent", "lodged_bonds", "rent_yoy"])
    statements = (ROOT / "sql/03_analysis.sql").read_text(encoding="utf-8").split(";")
    annual = pd.read_sql((ROOT / "sql/04_validation.sql").read_text(encoding="utf-8"), engine)
    assert_match(annual, tables["fact_affordability"], ["year", "income_geo"], ["indicative_ratio"])
    real = pd.read_sql(statements[2], engine)
    assert_match(real, tables["fact_real_rent"], ["month_key", "region_key"], ["real_rent_sep2026", "real_rent_yoy"])
    (ROOT / "sql/00_schema.sql").write_text("\n\n".join(ddl) + "\n", encoding="utf-8")
    engine.dispose()
    write_json(ROOT / "reports/sqlserver_verification.json", {"status": "PASS", "database": database, "server": cfg["sqlserver"],
        "native_rent_rows_compared": count, "foreign_keys": len(RELATIONSHIPS), "primary_keys": len(KEYS),
        "affordability_rows_compared": len(annual), "real_rent_rows_compared": len(real), "driver": drivers[-1]})
