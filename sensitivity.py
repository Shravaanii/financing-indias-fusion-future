"""
Learning-rate sensitivity: how much do the findings depend on the 12% learning rate?

Run after model.py:
    python sensitivity.py

For each learning rate from 5% to 20% it reruns the whole model with the same random
seed and reports Base-scenario results. The 12% row matches the main results exactly.

Writes: data/learning_rate_sensitivity.csv
"""

import os

import numpy as np
import pandas as pd

from model import DATA_DIR, RANDOM_SEED, SCENARIOS, build_pipeline, evaluate_plant

LEARNING_RATES = [0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20]


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    rows = []
    for lr in LEARNING_RATES:
        rng = np.random.default_rng(RANDOM_SEED)
        plants = build_pipeline(rng, learning_rate=lr)
        # Evaluate every scenario in the same order as model.py so the random draws line up
        results = [evaluate_plant(p, sc, rng) for sc in SCENARIOS for p in plants]
        base = [r for r in results if r["sc"] == "Base"]
        rows.append({
            "learning_rate_pct": round(lr * 100),
            "investment_l_cr": round(sum(r["cx"] for r in base) / 1e5, 2),
            "avg_project_irr_pct": round(float(np.mean([r["irr"] for r in base])), 2),
            "plants_dscr_ok": sum(r["dscr_ok"] for r in base),
            "plants_fully_bankable": sum(r["f"] == "Bankable" for r in base),
            "last_plant_min_dscr": base[-1]["d"],
        })
    table = pd.DataFrame(rows)
    table.to_csv(os.path.join(DATA_DIR, "learning_rate_sensitivity.csv"), index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
