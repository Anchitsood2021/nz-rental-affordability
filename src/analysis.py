"""Non-causal rental comparisons, uncertainty and shareable research figures."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.utils import ROOT, write_json


def growth_comparison(rents: pd.DataFrame, lags: int = 12) -> dict:
    """Estimate the annualised Auckland-minus-Canterbury log growth difference.

    Differencing log ratios avoids regressing trending levels. HAC uncertainty
    allows heteroskedasticity and serial correlation, conditional on the chosen
    lag/window specification. It does not remove composition bias in new bonds.
    """
    pivot = rents.pivot(index="month_key", columns="region_key", values="geometric_rent")
    change = np.log(pivot[2] / pivot[13]).diff().dropna()
    fitted = sm.OLS(change.to_numpy(), np.ones((len(change), 1))).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": True}, use_t=False)
    lower, upper = fitted.conf_int(alpha=0.05)[0]
    return {"method": "Mean monthly difference in log growth, OLS intercept with HAC covariance", "n": len(change),
        "hac_lags": lags, "annualised_relative_growth": float(np.expm1(fitted.params[0] * 12)),
        "lower_95": float(np.expm1(lower * 12)), "upper_95": float(np.expm1(upper * 12)),
        "p_value": float(fitted.pvalues[0]), "monthly_log_difference": float(fitted.params[0]),
        "lag1_autocorrelation": float(change.autocorr(1)), "interpretation": "Relative growth association in published new-tenancy aggregates; not a causal effect or household forecast."}


def analyse(tables: dict[str, pd.DataFrame]) -> dict:
    """Save transparent KPIs and figures from the validated data constellation."""
    rent = tables["fact_rent"]
    latest = rent.query("month_key==202609").set_index("region_key")
    annual = tables["fact_affordability"].query("year==2024").set_index("income_geo")
    real = tables["fact_real_rent"].query("month_key==202609").set_index("region_key")
    results = {"period": "September 2026", "period_key": 202609,
        "national": latest.loc[0].to_dict(), "auckland": latest.loc[2].to_dict(), "canterbury": latest.loc[13].to_dict(),
        "auckland_premium_canterbury": float(latest.loc[2, "geometric_rent"] / latest.loc[13, "geometric_rent"] - 1),
        "auckland_real_yoy": float(real.loc[2, "real_rent_yoy"]),
        "nz_real_yoy": float(real.loc[0, "real_rent_yoy"]),
        "nz_affordability_2024": float(annual.loc["R013", "indicative_ratio"]),
        "auckland_affordability_2024": float(annual.loc["R002", "indicative_ratio"]),
        "nonowner_ge30_share_2024": float(tables["fact_burden"].query("year==2024").nonowner_ge30_share.iloc[0]),
        "comparison": growth_comparison(rent), "sensitivity_hac6": growth_comparison(rent, lags=6)}
    write_json(ROOT / "reports/expected_values.json", results)
    charts = ROOT / "reports/figures"
    charts.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    for code, label, colour in [(0, "New Zealand", "#52606D"), (2, "Auckland", "#17324D"), (13, "Canterbury", "#007F86")]:
        data = rent.loc[rent.region_key == code]
        dates = pd.to_datetime(data.month_key.astype(str), format="%Y%m")
        ax.plot(dates, data.geometric_rent, label=label, color=colour, lw=2)
    ax.set(title="New-tenancy weekly rents | January 2019–September 2026", ylabel="Published geometric-mean rent (NZD / week)")
    ax.legend(frameon=False, ncol=3)
    fig.text(.02, -.03, "Source: MBIE / Tenancy Services, November 2026 release. New lodged bonds; unadjusted for dwelling mix.", fontsize=9)
    fig.savefig(charts / "rent_trend.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    geo = json.loads((ROOT / "data/raw/regions.geojson").read_text(encoding="utf-8"))
    patches, values = [], []
    for feature in geo["features"]:
        code = int(feature["properties"]["REGC2023_V1_00"])
        if code not in latest.index:
            continue
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for polygon in polygons:
            patches.append(Polygon(np.array(polygon[0])))
            values.append(float(latest.loc[code, "geometric_rent"]))
    fig, ax = plt.subplots(figsize=(7, 8), layout="constrained")
    collection = PatchCollection(patches, cmap="YlGnBu", linewidth=.35, edgecolor="white")
    collection.set_array(np.array(values))
    ax.add_collection(collection)
    ax.set(xlim=(165, 179.5), ylim=(-48, -33.5), title="September 2026 new-tenancy rents\nPublished geometric means, NZD per week")
    ax.set_aspect(1.3)
    ax.axis("off")
    fig.colorbar(collection, ax=ax, shrink=.6, label="NZD / week")
    fig.text(.02, -.02, "Sources: MBIE / Tenancy Services; Stats NZ 2023 regional boundaries.\n16 jurisdictions, including coastal waters; code 99 excluded.\nColours show rent levels, not affordability.", fontsize=9)
    fig.savefig(charts / "regional_rent_map.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    return results
