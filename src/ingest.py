"""Load provider files, preserving suppression and distinct geographic grains."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.utils import ROOT, config, save_frame, sha256, write_json

REGIONS = {1: "Northland", 2: "Auckland", 3: "Waikato", 4: "Bay of Plenty", 5: "Gisborne",
           6: "Hawke's Bay", 7: "Taranaki", 8: "Manawatū–Whanganui", 9: "Wellington", 12: "West Coast",
           13: "Canterbury", 14: "Otago", 15: "Southland", 16: "Tasman", 17: "Nelson", 18: "Marlborough", 0: "New Zealand"}
INCOME_GEO = {"R001": ("Northland", 1), "R002": ("Auckland", 2), "R003": ("Waikato", 3),
              "R004": ("Bay of Plenty", 4), "R005": ("Gisborne / Hawke's Bay", None), "R006": ("Taranaki", 7),
              "R007": ("Manawatū–Whanganui", 8), "R008": ("Wellington", 9),
              "R009": ("Tasman / Nelson / Marlborough / West Coast", None), "R010": ("Canterbury", 13),
              "R011": ("Otago", 14), "R012": ("Southland", 15), "R013": ("New Zealand", 0)}
METRICS = {"Lodged Bonds": "lodged_bonds", "Total Bonds": "lodged_bonds", "Active Bonds": "active_bonds",
           "Closed Bonds": "closed_bonds", "Median Rent": "median_rent", "Geometric Mean Rent": "geometric_rent",
           "Upper Quartile Rent": "upper_quartile", "Lower Quartile Rent": "lower_quartile",
           "Log Std Dev Weekly Rent": "log_std_dev"}


def restore_sources() -> list[dict]:
    """Extract only allow-listed files and reject modified or incomplete baselines."""
    manifest = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
    raw = ROOT / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ROOT / "data/source_snapshot.zip") as archive:
        for item in manifest:
            name = item["file"]
            if Path(name).name != name:
                raise ValueError("Unsafe manifest path")
            path = raw / name
            if not path.exists():
                path.write_bytes(archive.read(name))
            if sha256(path) != item["sha256"]:
                raise ValueError(f"Source hash mismatch: {name}; restore the pinned snapshot before continuing")
    return manifest


def numeric(series: pd.Series) -> pd.Series:
    """Parse source numbers without turning suppressed values into zero."""
    text = series.astype(str).str.strip().str.replace(",", "", regex=False)
    parsed = pd.to_numeric(text, errors="coerce")
    known_missing = {"", "NULL", "NA", "nan", "S", "C", "Q", "..", "...", "-"}
    unknown = sorted(set(text[parsed.isna()]) - known_missing)
    if unknown:
        raise ValueError(f"Unrecognised numeric tokens: {unknown}")
    return parsed


def raw_rent(filename: str, quarterly: bool = False) -> pd.DataFrame:
    """Read strings first so the provider's literal NA geography survives."""
    frame = pd.read_csv(ROOT / "data/raw" / filename, dtype=str, keep_default_na=False)
    date_column = "TimeFrame" if quarterly else "Time Frame"
    frame["date"] = pd.to_datetime(frame[date_column], format="%d/%m/%Y" if quarterly else "%Y-%m-%d")
    frame["source_location"] = frame["Location Id"].str.strip()
    for source, target in METRICS.items():
        if source in frame:
            frame[target] = numeric(frame[source])
    return frame


def income_table(archive: str, number: int) -> pd.DataFrame:
    """Read a named release table without relying on worksheet display layout."""
    with zipfile.ZipFile(ROOT / "data/raw" / archive) as zipped:
        frame = pd.read_csv(zipped.open(f"Table {number}.csv"), dtype=str, keep_default_na=False)
    for column in ["Estimate", "LowerCIB", "UpperCIB", "RSE", "SE"]:
        if column in frame:
            frame[column] = numeric(frame[column])
    return frame


def build_tables() -> tuple[dict[str, pd.DataFrame], dict]:
    """Construct a multi-fact constellation with explicit, non-additive rent grains."""
    cfg = config()
    audit: dict = {"excluded": {}, "notes": [], "raw_rows": {}}
    tables: dict[str, pd.DataFrame] = {}
    months = pd.date_range(cfg["start_month"], cfg["end_month"], freq="MS")
    tables["dim_month"] = pd.DataFrame({"month_key": months.year * 100 + months.month, "date": months,
        "year_month": months.strftime("%Y-%m"), "year": months.year, "month_number": months.month,
        "quarter": months.quarter, "quarter_key": months.year * 10 + months.quarter,
        "nz_fiscal_year_end": months.year + (months.month >= 4).astype(int)})
    tables["dim_region"] = pd.DataFrame([{"region_key": code, "region_name": name,
        "map_code": f"{code:02d}" if code else "NZ", "scope": "National" if code == 0 else "Region"}
        for code, name in sorted(REGIONS.items())])
    metric_names = list(dict.fromkeys(METRICS.values()))
    for source, fact, key in [("rent_region.csv", "fact_rent", "region_key"), ("rent_ta.csv", "fact_ta", "ta_key")]:
        frame = raw_rent(source)
        audit["raw_rows"][source] = len(frame)
        selected = frame.loc[frame.date.between(cfg["start_month"], cfg["end_month"])].copy()
        unknown = selected.source_location.isin(["-1", "NULL"])
        audit["excluded"][source + ": unknown geography"] = int(unknown.sum())
        selected = selected.loc[~unknown].copy()
        selected[key] = selected.source_location.astype(int).replace({-99: 0})
        selected["month_key"] = selected.date.dt.year * 100 + selected.date.dt.month
        if fact == "fact_ta":
            # National comes from the regional release; never duplicate it in TA comparisons.
            selected = selected.loc[selected.ta_key != 0].copy()
            tables["dim_ta"] = selected[[key, "Location"]].drop_duplicates().rename(columns={"Location": "ta_name"}).sort_values(key)
        selected = selected.sort_values([key, "month_key"])
        prior = selected[[key, "month_key", "geometric_rent"]].copy()
        prior["month_key"] += 100
        prior = prior.rename(columns={"geometric_rent": "prior_year_rent"})
        selected = selected.merge(prior, on=[key, "month_key"], how="left", validate="one_to_one")
        selected["rent_yoy"] = selected.geometric_rent / selected.prior_year_rent - 1
        tables[fact] = selected[["month_key", key] + metric_names + ["prior_year_rent", "rent_yoy"]].reset_index(drop=True)
    cpi = pd.read_csv(ROOT / "data/raw/cpi.csv", encoding="cp1252", dtype=str)
    cpi = cpi.loc[cpi.Series_reference == cfg["cpi_series"]].copy()
    cpi["year"] = cpi.Period.str[:4].astype(int)
    cpi["quarter"] = cpi.Period.str[5:7].astype(int) // 3
    cpi["quarter_key"] = cpi.year * 10 + cpi.quarter
    cpi["cpi_index"] = numeric(cpi.Data_value)
    cpi = cpi.loc[cpi.year.ge(2019) & cpi.quarter_key.le(20263), ["quarter_key", "cpi_index"]]
    tables["dim_quarter"] = cpi.sort_values("quarter_key").reset_index(drop=True)
    quarterly = tables["fact_rent"].loc[tables["fact_rent"].month_key.mod(100).mod(3).eq(0)].copy()
    quarterly["quarter_key"] = quarterly.month_key // 100 * 10 + quarterly.month_key.mod(100) // 3
    quarterly = quarterly.merge(cpi, on="quarter_key", validate="many_to_one")
    base_cpi = float(cpi.loc[cpi.quarter_key == 20263, "cpi_index"].iloc[0])
    quarterly["real_rent_sep2026"] = quarterly.geometric_rent * base_cpi / quarterly.cpi_index
    prior_cpi = cpi.copy().rename(columns={"cpi_index": "prior_cpi"})
    prior_cpi.quarter_key += 10
    quarterly = quarterly.merge(prior_cpi, on="quarter_key", how="left", validate="many_to_one")
    quarterly["real_rent_yoy"] = (1 + quarterly.rent_yoy) / (quarterly.cpi_index / quarterly.prior_cpi) - 1
    tables["fact_real_rent"] = quarterly[["month_key", "region_key", "quarter_key", "real_rent_sep2026", "real_rent_yoy"]]
    detail = raw_rent("rent_detail.csv", quarterly=True)
    audit["raw_rows"]["rent_detail.csv"] = len(detail)
    # The published national cells are usable without inventing an SA2-to-region correspondence.
    national = detail.loc[detail.source_location == "-99"].copy()
    national["month_key"] = national.date.dt.year * 100 + national.date.dt.month + 2
    national = national.rename(columns={"Dwelling Type": "dwelling_type", "Number Of Beds": "bedrooms"})
    national["cell_key"] = national.dwelling_type + " | " + national.bedrooms
    tables["dim_dwelling"] = national[["cell_key", "dwelling_type", "bedrooms"]].drop_duplicates().sort_values("cell_key")
    national["suppressed_rent"] = national.geometric_rent.isna().astype(int)
    tables["fact_dwelling"] = national[["month_key", "cell_key"] + metric_names + ["suppressed_rent"]].sort_values(["month_key", "cell_key"])
    audit["excluded"]["detail: non-national cells (retained in raw)"] = len(detail) - len(national)
    audit["notes"].append("SA2-2019 detail retained in raw; no unverified mapping or pooled small-area rent statistic. National published dwelling cells only enter the model.")
    tables["dim_income_geo"] = pd.DataFrame([{"income_geo": k, "income_geo_name": v[0], "matched_region_key": v[1]}
        for k, v in INCOME_GEO.items()])
    income = []
    for archive, year, status in [("income_rebase.zip", 2024, "Rebased 2019-2024"), ("income.zip", 2025, "2025 error notice - context only")]:
        region = income_table(archive, 4)
        region = region.loc[(region.MsCode == "M002") & (region.IncCode == "I001")].copy()
        for row in region.itertuples():
            income.append({"year": year, "income_geo": row.RegCode, "median_gross_income": row.Estimate,
                           "source_lower_bound": row.LowerCIB, "source_upper_bound": row.UpperCIB, "status": status})
    history = income_table("income_rebase.zip", 3)
    history = history.loc[(history.MsCode == "M002") & (history.IncCode == "I001A") & history.Year.astype(int).between(2019, 2023)]
    for row in history.itertuples():
        income.append({"year": int(row.Year), "income_geo": "R013", "median_gross_income": row.Estimate,
                       "source_lower_bound": row.LowerCIB, "source_upper_bound": row.UpperCIB, "status": "Rebased 2019-2024"})
    tables["fact_income"] = pd.DataFrame(income).sort_values(["year", "income_geo"])
    annual = tables["fact_income"].merge(tables["dim_income_geo"], on="income_geo", validate="many_to_one")
    annual["month_key"] = annual.year * 100 + 6
    rents = tables["fact_rent"][["month_key", "region_key", "geometric_rent"]]
    annual = annual.merge(rents, left_on=["month_key", "matched_region_key"], right_on=["month_key", "region_key"], how="left", validate="many_to_one")
    annual["indicative_ratio"] = 52 * annual.geometric_rent / annual.median_gross_income
    annual["unmatched_group"] = annual.matched_region_key.isna().astype(int)
    tables["fact_affordability"] = annual[["year", "income_geo", "geometric_rent", "median_gross_income", "indicative_ratio", "unmatched_group", "status"]]
    housing = income_table("income_rebase.zip", 11)
    housing = housing.loc[housing.MsCode == "M003"].rename(columns={"RegCode": "income_geo", "Year": "year", "Estimate": "housing_cost_ratio", "Flag": "source_flag"})
    housing["year"] = housing.year.astype(int)
    housing["housing_cost_ratio"] /= 100
    tables["fact_housing_cost"] = housing[["year", "income_geo", "housing_cost_ratio", "source_flag"]].sort_values(["year", "income_geo"])
    burden = income_table("income_rebase.zip", 10)
    burden = burden.loc[(burden.PerCode == "P003") & (burden.DwCode == "D002B")].copy()
    burden["year"] = burden.Year.astype(int)
    burden["nonowner_ge30_share"] = burden.Estimate / 100
    tables["fact_burden"] = burden[["year", "nonowner_ge30_share"]].sort_values("year")
    tables["dim_year"] = pd.DataFrame({"year": range(2019, 2026)})
    tables["security_user_region"] = pd.DataFrame([{"user_upn": "auckland.analyst@example.invalid", "region_key": 2}] +
        [{"user_upn": "national.analyst@example.invalid", "region_key": code} for code in sorted(REGIONS)])
    for name, table in tables.items():
        # CSV empty cells, rather than textual nan, are the shared null representation.
        table = table.replace([np.inf, -np.inf], np.nan).copy()
        tables[name] = table
        save_frame(name, table)
    audit["model_rows"] = {name: len(frame) for name, frame in tables.items()}
    audit["suppressed_national_dwelling_rents"] = int(national.suppressed_rent.sum())
    audit["unmatched_income_benchmark_rows"] = int(annual.unmatched_group.sum())
    audit["notes"].append("Income source bounds retained with their source labels; do not call these portfolio-computed 95% intervals.")
    write_json(ROOT / "reports/data_quality.json", audit)
    return tables, audit
