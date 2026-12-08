# Power BI Build Guide: Financing India's Fusion Future

This guide rebuilds `fusion_finance_dashboard.pbix` from scratch in **Power BI Desktop** (free, Windows).
Canvas: **1920 × 1480 px**, one page. Each phase ends with a **CHECK**. Do not move on until it passes.

All files are in the `powerbi/` folder:
- six tables: `fact_projects.csv`, `fact_generation.csv`, `fact_policy_levers.csv`, `fact_fx_sensitivity.csv`, `fact_capital_stack.csv`, `dim_risk.csv`
- `fusion_measures.dax` (all measures), `fusion_theme.json` (theme)
- `assets/canvas_background_1920x1480.png` (page background with the header art)

If the CSVs are missing, run `python model.py` and then `python export_powerbi.py` from the repository root.

---

## Phase 1: Canvas and theme
1. Open Power BI Desktop and start a **Blank report**.
2. Click an empty part of the canvas. In the **Format page** pane (paint-roller icon), open **Canvas settings**: Type = **Custom**, Width **1920**, Height **1480**, Vertical alignment **Top**.
3. **Canvas background**: click **Browse**, choose `assets/canvas_background_1920x1480.png`, set Image fit = **Fit** and Transparency = **0%**.
4. **Wallpaper**: colour `#07111D`, transparency 0%.
5. **View** tab > **Themes** dropdown > **Browse for themes** > choose `fusion_theme.json`.
6. **View** tab > **Fit to page**.

**CHECK:** a dark navy page with the sidebar panel on the left and the glowing header art across the top.

## Phase 2: Load the data
1. **Home** > **Get data** > **Text/CSV**. Load the six CSVs one at a time.
2. Click **Transform data** and check the column types:
   - `fact_projects`: scenario, project, state, status, cod_decade = Text · cod_year, total_capex_inr_cr, overnight_capex_inr_cr, idc_inr_cr, prob_dscr_ok_pct = Whole number · capacity_gw, capacity_factor, risk_score, bankability_score, project_irr_pct, equity_irr_pct, min_dscr, risk_c1 to risk_c6, gen_2050_twh = Decimal number · dscr_ok = True/False
   - `fact_generation`: year = Whole number · gen_twh = Decimal number
   - `fact_policy_levers`: projects_clearing_dscr, sort = Whole number · gw_unlocked = Decimal number
   - `fact_fx_sensitivity`: avg_min_dscr = Decimal number · sort = Whole number
   - `fact_capital_stack`: share_pct = Decimal number
   - `dim_risk`: sort = Whole number · weight = Decimal number
3. Click **Close & Apply**.

**CHECK:** the Data pane shows 6 tables. `fact_projects` has 30 rows (10 plants × 3 scenarios).

## Phase 3: Model
1. **Modeling** > **New table**, paste: `dim_state = DISTINCT ( fact_projects[state] )`
2. Open **Model view** (left icon bar). Drag `dim_state[state]` onto `fact_projects[state]`: One-to-many, cross-filter **Single**, active.
3. Drag `dim_state[state]` onto `fact_generation[state]` with the same settings.
4. Leave the other tables unconnected.
5. **Sort by column** (Table view > select the column > Column tools > Sort by column):
   - `dim_risk[dimension]` by `dim_risk[sort]`
   - `fact_policy_levers[lever]` by `fact_policy_levers[sort]`
   - `fact_fx_sensitivity[fx_case]` by `fact_fx_sensitivity[sort]`
6. Set **Summarization = Don't summarize** on `fact_projects[cod_year]` and `fact_generation[year]`.

**CHECK:** Model view shows `dim_state` with exactly two relationship lines, to `fact_projects` and `fact_generation`.

## Phase 4: Measures
Open `fusion_measures.dax`. For each measure: right-click the table **fact_projects** > **New measure**, paste one measure, press Enter. (Do not paste the `dim_state` line again; it is a table, not a measure.)

Set formats (select the measure > Measure tools): Investment L Cr = 2 decimals · Capacity GW = 1 · Gen 2050 TWh = 0 · Avg Project IRR and Avg Equity IRR = 2 · Avg Risk = 1.

**CHECK:** make a temporary Card for each measure with Scenario = Base: Investment L Cr **5.28** · Gen 2050 TWh **62** · Avg Project IRR **7.21** · Avg Risk **53.1** · DSCR OK Count **6** · Bankable Count **3** · Project Count **10**. Delete the temporary cards afterwards.

## Phase 5: Header, slicers and sidebar
Set every position in **Format > General > Properties > Size and position** (X, Y, Width, Height).

**Header text boxes** (Insert > Text box; background off, no border):

| Text | Style (centred) | X | Y | W | H |
|---|---|---|---|---|---|
| `FINANCIAL READINESS · INVESTMENT RISK` | 14 pt, `#F5A623` | 199 | 18 | 486 | 32 |
| `Financing India's Fusion Future` | Georgia 40 pt bold, white | 206 | 50 | 991 | 66 |
| `Assessing bankability, investment risk and policy pathways for commercial fusion in India, 2026–2050.` | 16 pt | 258 | 105 | 970 | 41 |
| `ILLUSTRATIVE PROJECT PIPELINE` | 14 pt bold, `#F5A623` | 1592 | 15 | 300 | 35 |
| `Modelled sites, not announced plants` | 14 pt, white | 1572 | 35 | 337 | 35 |
| `DSCR covenant: 1.30x · Gearing: 65% · 18-yr tenor · Monte Carlo: 5,000 draws/project` | 14 pt | 689 | 186 | 761 | 37 |

**Slicers:**
- **Scenario**: field `fact_projects[scenario]`, Style = Dropdown, **Single select ON**, Select all OFF. X 200, Y 168, W 230, H 60. Select **Base**.
- **State**: field `dim_state[state]` (not fact_projects), Style = Dropdown, Single select OFF, Select all ON. X 470, Y 168, W 230, H 60.

**Sidebar:**
- Text boxes: `FUSION FINANCE` (16 pt bold, white; X 12, Y 82, W 188, H 38) and `INDIA · 2026–2050` (12 pt, `#F5A623`, centred; X 5, Y 120, W 172, H 25).
- **Bookmarks** (View > Bookmarks > Add). For each, set the slicers first, then click Add and rename:

| Bookmark | Scenario slicer | State slicer |
|---|---|---|
| Overview | Base | All |
| Base Case | Base | (unchanged) |
| Conservative Case | Conservative | (unchanged) |
| Accelerated Case | Accelerated | (unchanged) |
| Rajasthan | (unchanged) | Rajasthan |
| Tamil Nadu | (unchanged) | Tamil Nadu |
| All States | (unchanged) | All |

  So that a scenario button does not reset the state (and the other way round):
  1. For **Base Case**, **Conservative Case** and **Accelerated Case**: click the Scenario slicer on the canvas so only it is selected, open the bookmark's **…** menu, tick **Selected visuals**, then click **Update**.
  2. For **Rajasthan**, **Tamil Nadu** and **All States**: do the same with only the State slicer selected.
  3. Leave **Overview** on **All visuals**.
- **Buttons** (Insert > Buttons > Blank), each with **Action** on, Type = **Bookmark**, pointing to the bookmark with the same name:

| Button | X | Y | W | H |
|---|---|---|---|---|
| Overview (fill `#1D8A5F`, white text) | 8 | 198 | 170 | 52 |
| Base Case | 5 | 278 | 178 | 78 |
| Conservative Case | 8 | 380 | 175 | 82 |
| Accelerated Case | 5 | 482 | 178 | 82 |
| Rajasthan | 5 | 598 | 178 | 78 |
| Tamil Nadu | 5 | 702 | 178 | 78 |
| All States | 8 | 815 | 175 | 75 |

  In Power BI Desktop, hold **Ctrl** and click a button to test it.

**CHECK:** Ctrl-clicking Conservative Case switches the Scenario slicer to Conservative; Ctrl-clicking Overview returns to Base and All states.

## Phase 6: KPI cards
Visual: **Card (new)**. Add the measure, then rename the field (double-click it in the Data well) to the title below; the card shows that name as its label. Visual border on, width 2, in the border colour.

| Field (measure) | Rename to | Border colour | X | Y | W | H |
|---|---|---|---|---|---|---|
| KPI Investment | Total Investment Required | `#F5B942` | 200 | 250 | 262 | 82 |
| KPI Generation | Generation by 2050 | `#2ED6C4` | 498 | 250 | 265 | 82 |
| KPI IRR | Average Project IRR | `#65A9FF` | 798 | 250 | 242 | 82 |
| KPI Risk | Average Risk Score | `#B49AFF` | 1072 | 250 | 288 | 82 |
| KPI DSCR | Projects Meeting DSCR | `#F5A623` | 1397 | 247 | 230 | 83 |
| KPI Bankable | Bankable Projects | `#2ED681` | 1658 | 250 | 252 | 80 |

**CHECK (Base):** ₹5.28 L Cr · 62 TWh · 7.21% · 53.1 / 100 · 6 of 10 · 3 of 10.
Conservative: ₹6.34 L Cr · 33 TWh · 4.42% · 53.1 / 100 · 0 of 10 · 0 of 10.
Accelerated: ₹4.49 L Cr · 65 TWh · 9.37% · 53.1 / 100 · 9 of 10 · 8 of 10.
(The risk score is the same in every scenario by design: the risk weights do not change by scenario.)

## Phase 7: Row 1 charts
For every chart from here on: Title on (Segoe UI Semibold 14, `#E8F0FA`), Subtitle on (10 pt, `#8FA6C1`), background `#0E1F33`, border `#1F3A5A` with 14 px radius, gridlines `#1B3350`.

**7.1 Project Risk vs. Bankability**: Scatter chart. X 188, Y 355, W 750, H 362.
- Values = `project` · X axis = `risk_score` (Average) · Y axis = `bankability_score` (Average) · Size = `capacity_gw` (Sum) · Legend = `cod_decade`
- X axis 48–58, title `Risk score (higher = riskier)` · Y axis 40–85, title `Bankability score`
- Subtitle: `Risk score vs. bankability score · Bubble size represents project capacity (GW)`

**7.2 Planned Fusion Capacity by State**: Clustered bar chart. X 950, Y 358, W 458, H 365.
- Y axis = `fact_projects[state]` · X axis = `capacity_gw` (Sum) · sort by capacity, descending
- Subtitle: `Planned fusion capacity (GW) across Indian states`

**7.3 Project Financing Mix**: Donut chart. X 1428, Y 358, W 492, H 365.
- Legend = **`instrument_short`** · Values = `share_pct` (Sum) · Tooltips = `instrument`
- Legend on, position Right · Detail labels off
- Subtitle: `Share of total project financing by instrument (%)`

**CHECK:** 10 bubbles; Kalpakkam sits lower-right; the donut legend shows all six labels in full.

## Phase 8: Row 2
**8.1 Portfolio table**: Table. X 188, Y 732, W 1111, H 379.
- Columns in order: project, state, cod_year, capacity_gw, total_capex_inr_cr, risk_score, bankability_score, project_irr_pct, min_dscr, prob_dscr_ok_pct, status (numeric columns: **Don't summarize** or Sum, since there is one row per plant).
- Rename the headers (double-click each field in the Columns well): **Project, State, COD, Capacity (GW), Capex (₹ Cr), Risk, Bankability, Project IRR (%), Min. DSCR, DSCR Success (%), Status**.
- Conditional formatting (Format > Cell elements > Font colour > fx > Format style **Field value**):
  - Risk → `Risk Color` · Min. DSCR → `DSCR Color` · Status and Project → `Status Color` · DSCR Success (%) → `Prob Color`

**8.2 Key Drivers of Portfolio Risk**: Clustered bar chart. X 1319, Y 732, W 590, H 379.
- Y axis = `dim_risk[dimension]` · X axis = measure `Risk Contribution`
- Subtitle: `Contribution of key risk factors across the selected portfolio`
- Expected (Base): Technology 18.8 · Regulatory 8.6 · Fuel 7.9 · Construction 8.4 · Offtake 6.3 · Grid 3.1 (total 53.1)

**CHECK:** the last two table rows are Gorakhpur (1.70, Bankable) and Haripur (1.80, Bankable). Kalpakkam shows 0.77 in red, Not Bankable, 4%.

## Phase 9: Row 3
**9.1 Projected Electricity Generation**: Line chart. X 179, Y 1118, W 503, H 363.
- X axis = `fact_generation[year]` (Categorical) · Y axis = measure `Gen TWh by Scenario` · Legend = `fact_generation[scenario]`
- Subtitle: `TWh by year, by scenario`
- Expected in 2050: Conservative 33 · Base 62 · Accelerated 65

**9.2 Monte Carlo: Probability of Meeting the 1.30x Covenant**: Clustered bar chart. X 702, Y 1118, W 580, H 360.
- Y axis = `project` · X axis = `prob_dscr_ok_pct` (Maximum) · sort descending · bar colour: fx > Field value > `Prob Color`
- X axis 0–100, title on: `% of 5,000 simulations`
- **Analytics** pane (magnifying-glass icon) > **X-Axis Constant Line** > Add > Value **70**, dashed, colour `#E8F0FA`, data label on
- Subtitle: `Share of 5,000 correlated simulations clearing 1.30x · dashed line = 70% bankable threshold`

**9.3 Policy Levers: Improving Bankability**: Clustered bar chart. X 1300, Y 1118, W 620, H 360.
- Y axis = `lever` · X axis = `projects_clearing_dscr` (Maximum) · X axis maximum 10 · **Data labels ON**
- Subtitle: `Projects clearing DSCR ≥ 1.30x (of 10) · hypothetical support, none exists for fusion today`
- Expected: 6 · 9 · 9 · 9 · 10

## Phase 10: Interactivity and final checks
1. **Format** > **Edit interactions**: select the Scenario slicer and set the generation line chart to **None**, so it always shows all three scenarios.
2. Rename the page **Overview** (double-click the page tab).
3. Test all 3 scenarios × All states / Rajasthan / Tamil Nadu. Numbers must change and no visual should show an error.
4. Final checklist: canvas 1920 × 1480 · Base KPIs 5.28 / 62 / 7.21 / 53.1 / 6 of 10 / 3 of 10 · donut sums to 100 · generation chart has 3 lines · Monte Carlo has 10 bars and the 70% line · "Illustrative" and "hypothetical" labels visible · no overlapping visuals (View > Selection pane).
5. Save as `fusion_finance_dashboard.pbix`.

## Phase 11: Export
- **File** > **Export** > **Export to PDF** gives a full-resolution copy of the whole 1920 × 1480 page. Convert it to PNG for `docs/images/dashboard.png`.
- The FX sensitivity result (`fact_fx_sensitivity`) is shown in the web dashboard (`docs/index.html`); the Power BI canvas has no free space for it.
