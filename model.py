"""
Financing India's Fusion Future - financial model.

What it does
------------
1. Builds an illustrative pipeline of 10 fusion plants at real NPCIL site locations.
2. Estimates the capital cost of each plant with a learning curve.
3. For three scenarios (Conservative, Base, Accelerated) it calculates, per plant:
   - minimum debt-service coverage ratio (DSCR) in the ramp-up year
   - project IRR and equity IRR (real, constant-2026 INR)
   - probability of clearing the 1.30x DSCR covenant (Monte Carlo, 5,000 draws)
   - a weighted risk score and a bankability status
4. Tests hypothetical policy levers (viability-gap funding, concessional debt)
   and foreign-exchange (FX) stress on the foreign-currency share of debt.

Run
---
    python model.py

Outputs (folder data/)
----------------------
    dashboard.json            all results in one file (read by export_powerbi.py and build_web.py)
    projects.csv              one row per plant per scenario
    policy_levers.csv         plants clearing the covenant under each support option
    fx_sensitivity.csv        portfolio average minimum DSCR under FX stress
    capital_stack.csv         assumed financing mix

Every input below is listed, with its source or status, in assumptions_register.csv.
All money is in INR crore (1 crore = 10 million), constant-2026 prices.
"""

import json
import os

import numpy as np
import pandas as pd

DATA_DIR = "data"
RANDOM_SEED = 42  # fixed seed so every run gives identical results

# ---------------------------------------------------------------------------
# 1. Inputs
# ---------------------------------------------------------------------------
USD_INR = 95.5                 # exchange rate, INR per USD
INFLATION = 0.045              # long-run inflation (RBI target band)
NOMINAL_DEBT_RATE = 0.09       # nominal cost of debt
REAL_DEBT_RATE = (1 + NOMINAL_DEBT_RATE) / (1 + INFLATION) - 1   # about 4.3%

TAX_RATE = 0.2517              # corporate tax (Sec 115BAA)
DEBT_TENOR_YEARS = 18          # loan repaid as an annuity over 18 years
GEARING = 0.65                 # share of capital cost funded by debt
OPEX_SHARE = 0.025             # operating cost per year, as a share of capex
PLANT_LIFE_YEARS = 30
DEPRECIATION_YEARS = 25
DSCR_COVENANT = 1.30           # minimum DSCR lenders require
FOREIGN_DEBT_SHARE = 0.22      # share of debt raised in foreign currency (ECB)

FIRST_PLANT_CAPEX_USD_PER_KW = 8500
LEARNING_RATE = 0.12           # capex falls 12% each time cumulative capacity doubles
TARIFF_INR_PER_KWH = 11.5      # real tariff
CAPACITY_FACTOR_CAP = 0.95
RAMP_UP = {1: 0.80, 2: 0.90}   # output in operating years 1 and 2; 100% after that

MC_DRAWS = 5000                # Monte Carlo draws per plant per scenario
BANKABLE_PROBABILITY = 70      # % of draws that must clear the covenant
MARGINAL_DSCR = 1.15
MARGINAL_PROBABILITY = 40

# Scenario = (capex multiplier, tariff multiplier, capacity-factor change, delay in years)
SCENARIOS = {
    "Conservative": (1.20, 0.90, -0.05, 3),
    "Base":         (1.00, 1.00,  0.00, 0),
    "Accelerated":  (0.85, 1.05,  0.03, -2),
}

# Risk score: six dimensions, each scored 0-100, combined with these weights
RISK_DIMENSIONS = [
    "Technology Maturity", "Regulatory & Licensing", "Fuel & Supply Chain",
    "Construction & EPC", "Offtake / Counterparty", "Grid Evacuation",
]
RISK_WEIGHTS = np.array([0.28, 0.17, 0.15, 0.15, 0.15, 0.10])

# Illustrative state-level scores (higher = riskier). Replace with MoP DISCOM ratings.
OFFTAKE_RISK = {
    "West Bengal": 55, "Haryana": 40, "Rajasthan": 42, "Uttar Pradesh": 58,
    "Karnataka": 38, "Tamil Nadu": 36, "Maharashtra": 44, "Gujarat": 32,
}
GRID_RISK = {
    "West Bengal": 40, "Haryana": 35, "Rajasthan": 28, "Uttar Pradesh": 42,
    "Karnataka": 30, "Tamil Nadu": 26, "Maharashtra": 30, "Gujarat": 24,
}

# Pipeline: (name, state, capacity GW, base commissioning year, construction years)
PIPELINE = [
    ("Kalpakkam Fusion Demo",    "Tamil Nadu",    0.5, 2044, 8),
    ("Kudankulam Fusion Annexe", "Tamil Nadu",    0.8, 2045, 7),
    ("Tarapur Fusion Hub",       "Maharashtra",   0.8, 2045, 7),
    ("Kakrapar Fusion Park",     "Gujarat",       1.0, 2046, 7),
    ("Kaiga Fusion Station",     "Karnataka",     0.8, 2046, 7),
    ("Rawatbhata Fusion",        "Rajasthan",     1.0, 2047, 6),
    ("Narora Fusion Complex",    "Uttar Pradesh", 1.0, 2048, 6),
    ("Mahi Banswara Fusion",     "Rajasthan",     1.0, 2048, 6),
    ("Gorakhpur Fusion",         "Haryana",       0.8, 2049, 6),
    ("Haripur Fusion",           "West Bengal",   0.8, 2050, 6),
]

# Assumed financing mix (shares of total funding). Debt = 65%, equity = 35%.
CAPITAL_STACK = [
    ("Commercial bank debt (INR)",   GEARING * 0.38),
    ("ECB / foreign-currency loan",  GEARING * 0.22),
    ("Green & transition bonds",     GEARING * 0.20),
    ("Multilateral (ADB/WB/NDB)",    GEARING * 0.20),
    ("Sponsor / PSU equity",         (1 - GEARING) * 0.70),
    ("Private equity & climate VC",  (1 - GEARING) * 0.30),
]

# Hypothetical support options: (label, grant share of capex, nominal debt rate)
POLICY_LEVERS = [
    ("No support (base)",       0.0, NOMINAL_DEBT_RATE),
    ("VGF 20% of capex",        0.2, NOMINAL_DEBT_RATE),
    ("VGF 30% of capex",        0.3, NOMINAL_DEBT_RATE),
    ("Concessional debt 6.5%",  0.0, 0.065),
    ("VGF 30% + 6.5% debt",     0.3, 0.065),
]

# FX cases: (label, rupee depreciation multiplier on foreign debt service, hedge cost factor)
FX_CASES = [
    ("Spot",             1.0, 1.0),
    ("Mild +10%",        1.1, 1.0),
    ("Severe +20%",      1.2, 1.0),
    ("Hedged (3% cost)", 1.0, 1 + FOREIGN_DEBT_SHARE * 0.03),
]


# ---------------------------------------------------------------------------
# 2. Building blocks
# ---------------------------------------------------------------------------
def annuity_factor(rate, years):
    """Share of the loan paid each year (interest + principal) on an annuity loan."""
    return rate / (1 - (1 + rate) ** -years)


def minimum_dscr(capacity_gw, capex_cr, capacity_factor, construction_years,
                 debt_rate=REAL_DEBT_RATE, grant_share=0.0,
                 capex_mult=1.0, tariff_mult=1.0, cf_mult=1.0,
                 delay_years=0.0, fx_mult=1.0):
    """
    DSCR in the first operating year (80% ramp-up), which is the hardest year.
    DSCR = cash available after tax / annual debt service.
    Works on single numbers or on NumPy arrays (for Monte Carlo).
    Returns (dscr, interest during construction in INR crore).
    """
    capex = capex_cr * capex_mult
    # Interest during construction (IDC): about half the loan is drawn on average
    idc = capex * (1 - grant_share) * GEARING * debt_rate * (construction_years + delay_years) / 2
    debt = GEARING * capex * (1 - grant_share) + idc
    # Foreign-currency share of debt service grows if the rupee falls
    debt_service = (debt * annuity_factor(debt_rate, DEBT_TENOR_YEARS)
                    * (1 - FOREIGN_DEBT_SHARE + FOREIGN_DEBT_SHARE * fx_mult))

    energy_kwh = capacity_gw * 8760 * 1e6 * np.minimum(capacity_factor * cf_mult, CAPACITY_FACTOR_CAP)
    revenue = energy_kwh * RAMP_UP[1] * TARIFF_INR_PER_KWH * tariff_mult / 1e7   # INR crore
    ebitda = revenue - OPEX_SHARE * capex
    tax = TAX_RATE * np.maximum(0, ebitda - (capex + idc) / DEPRECIATION_YEARS)
    return (ebitda - tax) / debt_service, idc


def irr_pct(cash_flows):
    """Internal rate of return (%) by bisection. Cash flows start at year 0."""
    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        npv = sum(cf / (1 + mid) ** t for t, cf in enumerate(cash_flows))
        if npv > 0:
            low = mid
        else:
            high = mid
    return mid * 100


def bankability_status(dscr, probability_pct):
    if dscr >= DSCR_COVENANT and probability_pct >= BANKABLE_PROBABILITY:
        return "Bankable"
    if dscr >= MARGINAL_DSCR or probability_pct >= MARGINAL_PROBABILITY:
        return "Marginal"
    return "Not Bankable"


def build_pipeline(rng, learning_rate=LEARNING_RATE):
    """
    Base-case data for each plant: overnight capex (learning curve x random site factor),
    six risk scores, and capacity factor (improves with each plant).
    The random draws happen in a fixed order, so the seed fully determines the result.
    """
    plants = []
    cumulative_gw = 0.0
    first_gw = PIPELINE[0][2]
    for i, (name, state, gw, cod, construction) in enumerate(PIPELINE):
        cumulative_gw += gw
        site_factor = rng.uniform(0.95, 1.08)  # site / EPC cost variation
        # Learning curve: cost x (1 - LR) for every doubling of cumulative capacity
        capex_usd_per_kw = (FIRST_PLANT_CAPEX_USD_PER_KW
                            * (cumulative_gw / first_gw) ** np.log2(1 - learning_rate)
                            * site_factor)
        capex_cr = capex_usd_per_kw * gw * 1e6 * USD_INR / 1e7

        # Risk scores (0-100, higher = riskier). Technology, construction and
        # fuel risk fall as more plants are built; offtake and grid depend on state.
        technology = 78 - 2.2 * i + rng.normal(0, 2)
        regulatory = 48 + rng.normal(0, 4)
        fuel = 58 - 1.2 * i
        construction_risk = 62 - 1.5 * i + rng.normal(0, 3)
        risk = np.array([technology, regulatory, fuel, construction_risk,
                         OFFTAKE_RISK[state], GRID_RISK[state]]).clip(5, 95)

        capacity_factor = 0.78 + 0.012 * i
        plants.append(dict(name=name, state=state, gw=gw, cod=cod, construction=construction,
                           capex=capex_cr, risk=risk, cf=capacity_factor))
    return plants


# ---------------------------------------------------------------------------
# 3. Scenario results
# ---------------------------------------------------------------------------
def evaluate_plant(plant, scenario, rng):
    capex_mult, tariff_mult, cf_change, delay = SCENARIOS[scenario]
    gw, construction = plant["gw"], plant["construction"]
    capex = plant["capex"] * capex_mult
    cf = plant["cf"] + cf_change

    dscr, idc = minimum_dscr(gw, plant["capex"], cf, construction,
                             capex_mult=capex_mult, tariff_mult=tariff_mult)
    total_capex = capex + idc

    # Cash flows for IRR: capex spread evenly over construction, then 30 operating years
    def revenue(year):
        return (gw * 8760 * 1e6 * min(cf, CAPACITY_FACTOR_CAP) * RAMP_UP.get(year, 1.0)
                * TARIFF_INR_PER_KWH * tariff_mult / 1e7)

    depreciation = total_capex / DEPRECIATION_YEARS
    debt_service = (GEARING * capex + idc) * annuity_factor(REAL_DEBT_RATE, DEBT_TENOR_YEARS)
    project_cf = [-capex / construction] * construction
    equity_cf = [-(1 - GEARING) * capex / construction] * construction
    for year in range(1, PLANT_LIFE_YEARS + 1):
        ebitda = revenue(year) - OPEX_SHARE * capex
        after_tax = ebitda - TAX_RATE * max(0, ebitda - depreciation)
        project_cf.append(after_tax)
        equity_cf.append(after_tax - (debt_service if year <= DEBT_TENOR_YEARS else 0))

    # Monte Carlo. A common factor links capex overruns, construction delay and
    # tariff shocks; capacity factor varies independently.
    own = rng.normal(size=(MC_DRAWS, 2))
    common = rng.normal(size=MC_DRAWS)[:, None]
    mixed = np.sqrt(0.5) * common + np.sqrt(0.5) * own
    capex_shock = capex_mult * np.exp(0.2 * mixed[:, 0] - 0.02)
    tariff_shock = tariff_mult * np.exp(-0.03 * common[:, 0] + 0.095 * own[:, 1])
    cf_shock = rng.normal(1, 0.07, MC_DRAWS)
    delay_draw = np.clip(np.round(1.5 + 1.5 * mixed[:, 0]), 0, 6)
    mc_dscr, _ = minimum_dscr(gw, plant["capex"], cf, construction,
                              capex_mult=capex_shock, tariff_mult=tariff_shock,
                              cf_mult=cf_shock, delay_years=delay_draw)
    probability = (mc_dscr >= DSCR_COVENANT).mean() * 100

    risk_contrib = plant["risk"] * RISK_WEIGHTS
    risk_score = float(risk_contrib.sum())
    bankability = float(np.clip(100 * (0.5 * min(dscr / 1.6, 1) + 0.5 * (1 - risk_score / 100)), 0, 100))

    # Short keys keep dashboard.json compact for the web page; export_powerbi.py renames them.
    return dict(
        sc=scenario, n=plant["name"], s=plant["state"], y=plant["cod"] + delay, gw=gw,
        cf=round(cf, 3), cx=round(total_capex), cxo=round(capex), idc=round(idc),
        r=round(risk_score, 1), b=round(bankability, 1),
        irr=round(irr_pct(project_cf), 2), eirr=round(irr_pct(equity_cf), 2),
        d=round(float(dscr), 2), p=round(probability),
        f=bankability_status(dscr, probability), dscr_ok=bool(dscr >= DSCR_COVENANT),
        x=[round(float(v), 2) for v in risk_contrib],
    )


def policy_lever_results(plants):
    results = []
    for label, grant, nominal_rate in POLICY_LEVERS:
        rate = (1 + nominal_rate) / (1 + INFLATION) - 1
        passing = [p for p in plants
                   if minimum_dscr(p["gw"], p["capex"], p["cf"], p["construction"],
                                   debt_rate=rate, grant_share=grant)[0] >= DSCR_COVENANT]
        results.append(dict(l=label, n=len(passing), gw=round(sum(p["gw"] for p in passing), 1)))
    return results


def fx_results(plants):
    results = []
    for label, fx_mult, hedge_cost in FX_CASES:
        dscrs = [minimum_dscr(p["gw"], p["capex"], p["cf"], p["construction"], fx_mult=fx_mult)[0] / hedge_cost
                 for p in plants]
        results.append(dict(l=label, v=round(float(np.mean(dscrs)), 2)))
    return results


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    rng = np.random.default_rng(RANDOM_SEED)
    plants = build_pipeline(rng)

    rows = [evaluate_plant(p, sc, rng) for sc in SCENARIOS for p in plants]
    levers = policy_lever_results(plants)
    fx = fx_results(plants)
    stack = [dict(l=label, v=round(share * 100, 1)) for label, share in CAPITAL_STACK]

    with open(os.path.join(DATA_DIR, "dashboard.json"), "w") as f:
        json.dump(dict(P=rows, L=levers, X=fx, F=stack, DIM=RISK_DIMENSIONS), f)

    # Readable CSV copies of the results
    projects = pd.DataFrame(rows)
    for i in range(len(RISK_DIMENSIONS)):
        projects[f"risk_c{i + 1}"] = projects.x.str[i]
    projects.drop(columns="x").rename(columns={
        "sc": "scenario", "n": "project", "s": "state", "y": "cod_year", "gw": "capacity_gw",
        "cf": "capacity_factor", "cx": "total_capex_inr_cr", "cxo": "overnight_capex_inr_cr",
        "idc": "idc_inr_cr", "r": "risk_score", "b": "bankability_score", "irr": "project_irr_pct",
        "eirr": "equity_irr_pct", "d": "min_dscr", "p": "prob_dscr_ok_pct", "f": "status",
    }).to_csv(os.path.join(DATA_DIR, "projects.csv"), index=False)
    pd.DataFrame(levers).rename(columns={"l": "lever", "n": "projects_clearing_dscr", "gw": "gw_unlocked"}) \
        .to_csv(os.path.join(DATA_DIR, "policy_levers.csv"), index=False)
    pd.DataFrame(fx).rename(columns={"l": "fx_case", "v": "avg_min_dscr"}) \
        .to_csv(os.path.join(DATA_DIR, "fx_sensitivity.csv"), index=False)
    pd.DataFrame(stack).rename(columns={"l": "instrument", "v": "share_pct"}) \
        .to_csv(os.path.join(DATA_DIR, "capital_stack.csv"), index=False)

    # Integrity checks
    assert abs(sum(s["v"] for s in stack) - 100) < 0.2, "capital stack must sum to 100%"
    assert (projects.cx >= projects.cxo).all(), "total capex must include IDC"
    assert len(rows) == len(PIPELINE) * len(SCENARIOS)
    print(f"Model run complete: {len(rows)} plant-scenario rows written to {DATA_DIR}/")


if __name__ == "__main__":
    main()
