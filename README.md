# Financing India's Fusion Future

**Assessing bankability, investment risk and policy pathways for commercial fusion in India, 2026–2050.**

**[▶ Open the interactive dashboard](https://shravaanii.github.io/financing-indias-fusion-future/)** · [Power BI report](powerbi/fusion_finance_dashboard.pbix) · [Assumptions register](assumptions_register.csv)

![Power BI dashboard](docs/images/dashboard.png)

> **Illustrative model.** No commercial fusion plant exists today. The 10 plants are *modelled* at real NPCIL nuclear-site locations and are **not announced projects**. Every input is either sourced or clearly labelled as an assumption in [`assumptions_register.csv`](assumptions_register.csv).

---

## The question
If commercial fusion became available in India, could its first plants be financed by lenders who require a **minimum 1.30x debt-service coverage ratio (DSCR)**? And what would it take to make them bankable?

*DSCR = cash a plant earns after tax ÷ the loan payment due that year. At 1.30x, the plant earns ₹1.30 for every ₹1 it owes.*

## Key findings (constant-2026 ₹)

| Scenario | Investment | Generation 2050 | Avg project IRR | DSCR ≥ 1.30x | Fully bankable |
|---|---|---|---|---|---|
| Conservative | ₹6.34 L Cr | 33 TWh | 4.42% | 0 of 10 | 0 of 10 |
| **Base** | **₹5.28 L Cr** | **62 TWh** | **7.21%** | **6 of 10** | **3 of 10** |
| Accelerated | ₹4.49 L Cr | 65 TWh | 9.37% | 9 of 10 | 8 of 10 |

1. **Cost learning drives bankability.** The first plant (Kalpakkam, 2044) has a minimum DSCR of **0.77x**. The last (Haripur, 2050) reaches **1.80x**, with an 86% Monte Carlo pass rate.
2. **Two different tests.** 6 of 10 plants clear the 1.30x covenant on base-case numbers, but only 3 are *fully bankable*: they must also clear it in at least 70% of 5,000 simulations.
3. **Support changes the outcome.** Plants clearing 1.30x rise from 6 (no support) to 9 with a 20–30% viability-gap grant or 6.5% concessional debt, and to all 10 with a 30% grant plus 6.5% debt. *These levers are hypothetical; no fusion-specific support exists today.*
4. **FX risk is manageable.** With 22% of debt in foreign currency, the portfolio's average minimum DSCR moves only from 1.36x to 1.31x if the rupee falls 20%.
5. **The learning rate matters most.** At a 5% learning rate no plant clears the covenant; at 10%, 4 do; at 15–20%, 8 do (see [`learning_rate_sensitivity.csv`](data/learning_rate_sensitivity.csv)).
6. **Scale check.** The 8.5 GW pipeline costs ₹5.28 L Cr, roughly 28% of the ~₹19 L Cr estimated for India's whole 100 GW nuclear target.

### Learning-rate sensitivity (Base scenario)

| Learning rate | Investment | Avg project IRR | DSCR ≥ 1.30x | Fully bankable | Last plant DSCR |
|---|---|---|---|---|---|
| 5% | ₹6.54 L Cr | 5.45% | 0 of 10 | 0 of 10 | 1.28x |
| 8% | ₹5.97 L Cr | 6.17% | 3 of 10 | 0 of 10 | 1.48x |
| 10% | ₹5.62 L Cr | 6.68% | 4 of 10 | 3 of 10 | 1.63x |
| **12% (base)** | **₹5.28 L Cr** | **7.21%** | **6 of 10** | **3 of 10** | **1.80x** |
| 15% | ₹4.80 L Cr | 8.07% | 8 of 10 | 5 of 10 | 2.10x |
| 18% | ₹4.36 L Cr | 8.99% | 8 of 10 | 6 of 10 | 2.45x |
| 20% | ₹4.09 L Cr | 9.65% | 8 of 10 | 7 of 10 | 2.73x |

## The dashboard
Two versions show the same numbers:
- **Power BI report** ([`powerbi/fusion_finance_dashboard.pbix`](powerbi/fusion_finance_dashboard.pbix), canvas 1920 × 1480), with Scenario and State slicers and sidebar bookmark buttons.
- **Interactive web version** ([live link](https://shravaanii.github.io/financing-indias-fusion-future/), source in [`docs/index.html`](docs/index.html)), built with Chart.js. It also includes the FX sensitivity chart.

What it shows:
- **KPI cards:** investment, 2050 generation, average IRR, average risk, plants meeting the DSCR covenant, fully bankable plants.
- **Risk vs bankability scatter**, capacity by state and the financing mix.
- **Portfolio table** with colour-coded risk, DSCR and bankability status.
- **Monte Carlo** probability of meeting the covenant, and risk contribution by dimension.
- **Generation by scenario** and the **policy levers** chart.

## Method
- **Capex:** first-plant cost of $8,500/kW at ₹95.5/USD, a **12% learning rate per doubling of cumulative capacity**, a site/EPC factor, plus **interest during construction (IDC)**.
- **Basis:** all figures in **constant-2026 ₹**, with debt at the real rate: (1 + 9%) / (1 + 4.5%) − 1 ≈ 4.3%.
- **Financing:** 65% debt, 18-year annuity loan, 22% of debt in foreign currency, 25.17% tax.
- **Revenue:** real tariff of ₹11.5/kWh, capacity factors of 78–89%, 80% output in the first year. DSCR is tested in that first year, because it is the hardest year.
- **Scenarios:** Conservative / Base / Accelerated change capex, tariff, capacity factor and commissioning date.
- **Risk score:** six weighted dimensions (technology, regulation, fuel supply, construction, offtake, grid). The weights do not change by scenario, so the average risk score is 53.1 in all three.
- **Monte Carlo:** 5,000 draws per plant. One shared factor links capex overruns, construction delays and tariff shocks; capacity factor varies on its own.
- **Bankable status:** *Bankable* = DSCR ≥ 1.30x **and** P(DSCR ≥ 1.30x) ≥ 70%. *Marginal* = DSCR ≥ 1.15x or P ≥ 40%. Otherwise *Not Bankable*.

## Policy context
- The **SHANTI Act 2025** repealed the Atomic Energy Act 1962 and the Civil Liability for Nuclear Damage Act 2010, opened nuclear power to private participation, and supports a 100 GW by 2047 target. Sources: [Norton Rose Fulbright](https://www.nortonrosefulbright.com/en-be/knowledge/publications/dbff80e4/shanti-act-2025-rewiring-india-s-nuclear-liability-and-regulatory-architecture) and [Power Line](https://powerline.net.in/2026/02/05/nuclear-power-reforms-shanti-act-2025-opens-the-doors-for-private-sector-participation/).
- The ~₹19 lakh crore estimate for the 100 GW target comes from [Inc42](https://inc42.com/resources/indias-nuclear-revolution-has-restarted-rd-must-follow-fast/).
- *Whether the SHANTI Act covers fusion specifically has not been verified, and the model does not rely on it.*

## Limitations
- Tariff, first-plant capex, learning rate and operating cost are **assumptions**, not observed data. The tariff represents a "firm clean power" premium.
- Offtake and grid risk scores by state are **illustrative**. They should be replaced with Ministry of Power DISCOM ratings.
- Real-terms DSCR is slightly kinder in early years than a nominal loan schedule would be.
- 2050 generation counts each operating plant at full output (no ramp-up), so it is a slight overstatement for plants commissioned in 2049–2050.
- Policy levers are hypothetical.

## Repository structure
```
├── model.py                    financial model, Monte Carlo, policy levers, FX   -> data/
├── export_powerbi.py           builds the six Power BI tables                    -> powerbi/
├── build_web.py                refreshes the data inside the web dashboard       -> docs/index.html
├── sensitivity.py              learning-rate sensitivity (5–20%)                 -> data/
├── assumptions_register.csv    every input, with its source and status
├── requirements.txt
├── data/                       model outputs (dashboard.json + readable CSVs)
├── powerbi/
│   ├── fusion_finance_dashboard.pbix
│   ├── fact_*.csv, dim_risk.csv      tables the report loads
│   ├── fusion_measures.dax           all DAX measures
│   ├── fusion_theme.json             report theme
│   ├── COMPLETE_BUILD_GUIDE.md       step-by-step rebuild of the report
│   └── assets/                       canvas background and header art
└── docs/
    ├── index.html              interactive web dashboard (served by GitHub Pages)
    └── images/                 dashboard screenshot and layout draft
```

## Reproduce
Requires Python 3.10 or newer.
```bash
pip install -r requirements.txt
python model.py            # run the model
python export_powerbi.py   # write the Power BI tables
python build_web.py        # refresh the web dashboard
python sensitivity.py      # learning-rate table
```
The random seed is fixed, so every run gives the same numbers as above. To rebuild the Power BI report from scratch, follow [`powerbi/COMPLETE_BUILD_GUIDE.md`](powerbi/COMPLETE_BUILD_GUIDE.md).

## Tools
Python (NumPy, pandas) · Power BI (DAX, bookmarks, conditional formatting) · Chart.js · GitHub Pages

---
**Author:** Shravani Chavan · [GitHub](https://github.com/Shravaanii) · [LinkedIn](https://www.linkedin.com/in/shravani-chavan-)

© 2026 Shravani Chavan. All rights reserved. Shared for viewing and portfolio purposes. See [LICENSE](LICENSE).
