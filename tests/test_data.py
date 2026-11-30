"""Test grains, geography, suppression, inflation and inference failure modes."""
import json

import numpy as np
import pandas as pd
import pytest

from src.analysis import growth_comparison
from src.ingest import numeric
from src.utils import ROOT
from src.warehouse import KEYS, RELATIONSHIPS


@pytest.fixture(scope="module")
def tables():
    return {p.stem: pd.read_csv(p, keep_default_na=True) for p in (ROOT / "data/processed").glob("*.csv")}


@pytest.mark.parametrize("name", list(KEYS))
def test_grain_is_unique_and_not_null(tables, name):
    frame = tables[name]
    assert not frame[KEYS[name]].isna().any().any()
    assert not frame.duplicated(KEYS[name]).any()


@pytest.mark.parametrize("relation", RELATIONSHIPS)
def test_foreign_keys_do_not_multiply_facts(tables, relation):
    fact, key, dim, target = relation
    assert set(tables[fact][key]) <= set(tables[dim][target])
    assert len(tables[fact].merge(tables[dim], left_on=key, right_on=target, validate="many_to_one")) == len(tables[fact])


def test_suppressed_is_null_never_zero():
    actual = numeric(pd.Series(["NULL", "", "S", "1,200", "0"]))
    assert actual.iloc[:3].isna().all()
    assert actual.iloc[3:].tolist() == [1200, 0]
    with pytest.raises(ValueError, match="Unrecognised"):
        numeric(pd.Series(["confidential-new-token"]))


def test_region_and_national_grains(tables):
    assert len(tables["dim_region"]) == 17
    assert len(tables["dim_region"].query("scope=='Region'")) == 16
    assert len(tables["fact_rent"]) == 17 * 93
    assert (tables["fact_rent"].groupby("month_key").size() == 17).all()


def test_provider_known_values_and_rounding(tables):
    auckland = tables["fact_rent"].query("month_key==202609 and region_key==2").iloc[0]
    assert auckland.geometric_rent == 619
    assert auckland.median_rent == 640
    assert auckland.lodged_bonds == 4653
    assert (tables["fact_rent"].lodged_bonds.dropna() % 3 == 0).all()


def test_no_invented_grouped_income(tables):
    annual = tables["fact_affordability"]
    unmatched = annual.query("unmatched_group==1")
    assert set(unmatched.income_geo) == {"R005", "R009"}
    assert len(unmatched) == 4
    assert unmatched.indicative_ratio.isna().all()
    assert unmatched.geometric_rent.isna().all()


def test_affordability_units_and_year(tables):
    annual = tables["fact_affordability"].query("year==2024 and income_geo=='R002'").iloc[0]
    assert annual.indicative_ratio == pytest.approx(52 * annual.geometric_rent / annual.median_gross_income, abs=1e-10)
    assert annual.indicative_ratio == pytest.approx(.2700155452643916, abs=1e-10)
    assert tables["fact_income"].query("year==2025").status.str.contains("error notice").all()


def test_calendar_periods_not_row_offsets(tables):
    frame = tables["fact_rent"]
    assert frame.query("month_key<202001").rent_yoy.isna().all()
    current = frame.query("month_key==202609 and region_key==2").iloc[0]
    assert current.rent_yoy == pytest.approx(619 / 621 - 1, abs=1e-10)
    assert tables["dim_month"].query("month_key==202403").nz_fiscal_year_end.iloc[0] == 2024
    assert tables["dim_month"].query("month_key==202404").nz_fiscal_year_end.iloc[0] == 2025


def test_real_growth_formula_and_base(tables):
    row = tables["fact_real_rent"].query("month_key==202609 and region_key==2").iloc[0]
    assert row.real_rent_sep2026 == 619
    assert row.real_rent_yoy == pytest.approx((619 / 621) / (1368 / 1319) - 1, abs=1e-10)
    assert len(tables["fact_real_rent"]) == 527


def test_hac_sign_and_scale_on_known_growth():
    rows = []
    for t in range(72):
        rows.extend([{"month_key": t, "region_key": 2, "geometric_rent": 500*np.exp(.002*t)},
                     {"month_key": t, "region_key": 13, "geometric_rent": 400*np.exp(.001*t)}])
    result = growth_comparison(pd.DataFrame(rows))
    assert result["annualised_relative_growth"] == pytest.approx(np.expm1(.012), abs=1e-12)
    assert result["n"] == 71


def test_map_has_exactly_sixteen_keys():
    topology = json.loads((ROOT / "powerbi/nz_regions_2023.topojson").read_text(encoding="utf-8"))
    features = topology["objects"]["regions"]["geometries"]
    assert len(features) == 16
    assert {f["id"] for f in features} == {"01", "02", "03", "04", "05", "06", "07", "08", "09", "12", "13", "14", "15", "16", "17", "18"}


def test_independent_sql_has_full_comparison():
    result = json.loads((ROOT / "reports/duckdb_verification.json").read_text())
    assert result["status"] == "PASS"
    assert result["rent_rows_compared"] == 1581
    assert result["affordability_rows_compared"] == 31
    assert result["real_rent_rows_compared"] == 527
