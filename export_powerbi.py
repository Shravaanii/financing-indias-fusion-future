"""
Builds the six tables that the Power BI report loads.

Run after model.py:
    python export_powerbi.py

Reads:   data/dashboard.json
Writes:  powerbi/fact_projects.csv, fact_generation.csv, fact_policy_levers.csv,
         fact_fx_sensitivity.csv, fact_capital_stack.csv, dim_risk.csv
"""

import json
import os

import pandas as pd

from model import RISK_DIMENSIONS, RISK_WEIGHTS

OUT_DIR = "powerbi"
FIRST_YEAR, LAST_YEAR = 2044, 2050

PROJECT_COLUMNS = {
    "sc": "scenario", "n": "project", "s": "state", "y": "cod_year", "gw": "capacity_gw",
    "cf": "capacity_factor", "cx": "total_capex_inr_cr", "cxo": "overnight_capex_inr_cr",
    "idc": "idc_inr_cr", "r": "risk_score", "b": "bankability_score", "irr": "project_irr_pct",
    "eirr": "equity_irr_pct", "d": "min_dscr", "p": "prob_dscr_ok_pct", "f": "status",
}


SHORT_LABELS = {
    "Commercial bank debt (INR)": "Bank debt (INR)",
    "ECB / foreign-currency loan": "ECB loan",
    "Green & transition bonds": "Green bonds",
    "Multilateral (ADB/WB/NDB)": "Multilateral",
    "Sponsor / PSU equity": "Sponsor equity",
    "Private equity & climate VC": "PE & climate VC",
}


def cod_band(year):
    """Commissioning band used to colour the scatter chart."""
    if year <= 2045:
        return "2044-2045"
    if year <= 2048:
        return "2046-2048"
    return "2049+"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open("data/dashboard.json") as f:
        results = json.load(f)
    projects = pd.DataFrame(results["P"])

    # fact_projects: one row per plant per scenario
    for i in range(len(RISK_DIMENSIONS)):
        projects[f"risk_c{i + 1}"] = projects.x.apply(lambda v: v[i])
    projects["cod_decade"] = projects.y.apply(cod_band)
    # Annual generation in 2050 (TWh), counting only plants operating by 2050
    projects["gen_2050_twh"] = (projects.gw * 8.76 * projects.cf * (projects.y <= LAST_YEAR)).round(2)
    projects.drop(columns="x").rename(columns=PROJECT_COLUMNS) \
        .to_csv(os.path.join(OUT_DIR, "fact_projects.csv"), index=False)

    # fact_generation: TWh per plant per year, 0 before commissioning
    generation = [
        dict(scenario=r.sc, project=r.n, state=r.s, year=year,
             gen_twh=round(r.gw * 8.76 * r.cf, 2) if r.y <= year else 0)
        for r in projects.itertuples() for year in range(FIRST_YEAR, LAST_YEAR + 1)
    ]
    pd.DataFrame(generation).to_csv(os.path.join(OUT_DIR, "fact_generation.csv"), index=False)

    # Small lookup tables. "sort" keeps the chart order in Power BI.
    pd.DataFrame(results["L"]) \
        .rename(columns={"l": "lever", "n": "projects_clearing_dscr", "gw": "gw_unlocked"}) \
        .assign(sort=range(len(results["L"]))) \
        .to_csv(os.path.join(OUT_DIR, "fact_policy_levers.csv"), index=False)
    pd.DataFrame(results["X"]) \
        .rename(columns={"l": "fx_case", "v": "avg_min_dscr"}) \
        .assign(sort=range(len(results["X"]))) \
        .to_csv(os.path.join(OUT_DIR, "fact_fx_sensitivity.csv"), index=False)
    stack = pd.DataFrame(results["F"]).rename(columns={"l": "instrument", "v": "share_pct"})
    stack["instrument_short"] = stack.instrument.map(SHORT_LABELS)  # fits the donut legend
    stack.to_csv(os.path.join(OUT_DIR, "fact_capital_stack.csv"), index=False)
    pd.DataFrame({"dimension": RISK_DIMENSIONS, "sort": range(len(RISK_DIMENSIONS)),
                  "weight": [float(w) for w in RISK_WEIGHTS]}) \
        .to_csv(os.path.join(OUT_DIR, "dim_risk.csv"), index=False)

    print(f"Power BI tables written to {OUT_DIR}/")


if __name__ == "__main__":
    main()
