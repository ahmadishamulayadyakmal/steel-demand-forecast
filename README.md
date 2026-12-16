Moved to https://github.com/ahmadishamulayadyakmal/steel-market-china-indonesia/tree/main/demand

# Steel Demand Forecast — Indonesia & China by Sector

Can steel demand in the world's largest market and in Southeast Asia's
fastest-growing one be forecast — and what actually moves it?

This repo forecasts **apparent steel use (finished steel products)** for
**China (2018-2025 history, forecast to 2030)** and **Indonesia
(2021-2024 history, forecast to 2030)**, split into four sectors —
construction & infrastructure, manufacturing, automotive, and other
transport — and links demand to macro drivers and to the iron ore and
coking coal logistics that feed it.

## Key findings

### 1. China: demand has fallen 16.6% from its peak — and no trend model beats a flat line

- Apparent steel use fell from **954.4 Mt in 2021 to 796.0 Mt in 2025
  (-16.6%)**, down every year since 2021. The 2020 peak on the older
  vintage was 1006.3 Mt. Source: World Steel in Figures 2026.
- Backtest (train 2018-2022, test 2023-2025): the **naive flat forecast
  wins with MAPE 9.0%**, ahead of Holt damped trend (**12.85%**) and the
  linear trend (**20.5%**). The property-driven structural break makes
  mechanical trend extrapolation unreliable — so the forecast is honestly
  presented as a fan, not a single line.
- **2030 fan: 650.6 Mt (Holt trend) to 810.2 Mt (linear trend)**, with the
  flat naive at 796.0 Mt. The worldsteel Short Range Outlook anchor sits
  near the top of the fan: -2.0% in 2026 (780.1 Mt) and -1.0% in 2027
  (772.3 Mt) — revised down in the October 2026 SRO from -1.5% and flat
  in the April 2026 edition.
- The driver is construction, not the wider economy: demand growth
  correlates **-0.37 with GDP growth** and **-0.79 with vehicle-production
  growth** (2019-2025, n=7). Real estate investment fell **-17.2% in
  2025** (CNY 8.28 trillion, NBS), the fourth straight year of decline
  and the steepest yet, after -10.6% in 2024. Cars kept being built —
  34.53 million in 2025, a record — while steel demand fell. The
  property-investment correlation itself is weak (**+0.18**, 2021-2025,
  n=5): the construction story is in the levels, not in a tight
  year-to-year correlation.

### 2. Indonesia: small base, steady growth, construction-led

- Apparent steel consumption rose from **15.46 Mt in 2021 to 18.3 Mt in
  2024**, a **5.8% CAGR**. Source: IISIA via SEAISI.
- Base scenario (5.0%/yr from the 2024 base): **24.52 Mt in 2030**,
  range **22.5 Mt (low, 3.5%/yr) to 26.7 Mt (high, 6.5%/yr)**.
- Validation: the base scenario implies 19.2 Mt for 2025, against
  SEAISI's published 2025 forecast of 19.6 Mt — 1.99% apart.
- Construction dominates: **78%** of Indonesia's steel use (IISIA),
  about 14.3 Mt in 2024. By comparison, construction is 52% of China's
  use — 413.9 Mt in 2025 — and automotive is 12% (95.5 Mt) in China
  versus 5.5% (1.0 Mt) in Indonesia.

### 3. The raw-material lifeline is concentrated and long

- China imported **1,237.8 Mt of iron ore in 2024** (General
  Administration of Customs), about 70% of world imports: **62% from
  Australia and 22% from Brazil** by volume — and **1,258.7 Mt in 2025**,
  a record high (+1.8% year on year), even as crude steel output fell.
- Coking coal imports were **115 Mt in 2024**, about half overland from
  Mongolia (~46%), a quarter from Russia (~26%).
- Route length is the risk: Port Hedland to Qingdao is ~3,300 nautical
  miles (~10.6 days at 13 knots); Tubarao to Qingdao is ~10,800 nautical
  miles (~34.6 days) via the Cape of Good Hope. The Brazil route passes
  two chokepoints (Cape of Good Hope, Strait of Malacca); the Australia
  route passes the Lombok Strait and the South China Sea.

## Method

- **Data:** published figures only (worldsteel, NBS China, BPS Indonesia,
  IISIA/SEAISI, OICA, GAIKINDO, EURACOAL, customs data). Full citations,
  URLs and access date in [`data/SOURCES.md`](data/SOURCES.md).
- **China forecast:** Holt damped-trend exponential smoothing, linear
  trend on log demand, and a naive flat benchmark, all backtested on
  2023-2025. No model is hidden: all three are published in
  [`outputs/total_forecasts.csv`](outputs/total_forecasts.csv), plus the
  worldsteel SRO anchor for 2026-2027.
- **Indonesia forecast:** four realised annual points are too few for a
  time-series model, so the forecast is a transparent scenario model —
  growth rates (3.5% / 5.0% / 6.5% per year) applied to the 2024 base of
  18.3 Mt — validated against the realised 2021-2024 CAGR of 5.8% and the
  SEAISI 2025 forecast.
- **Sector forecasts:** total demand × sector shares, held at the latest
  published allocation. Sector shares are **labelled allocations, not
  reported sectoral demand**: China uses the worldsteel global end-use
  split for 2025; Indonesia uses the IISIA construction share of 78%,
  with the residual allocated by worldsteel global non-construction
  proportions. See `src/build_data.py` for the derivation.
- **Drivers:** correlations use growth rates only (levels would be
  spurious) and are only reported with at least 5 overlapping years.

## How to run

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/build_data.py   # rebuild data/ from data/raw/
.venv/bin/python src/forecast.py     # rebuild outputs/
.venv/bin/python src/validate_data.py
streamlit run app/app.py             # dashboard
```

The notebook is regenerated with `notebooks/build_notebook.py` and
executed with `jupyter nbconvert --execute`.

## Files

- `data/` — cleaned CSVs + `SOURCES.md`; `data/raw/` — transcribed source tables
- `notebooks/01_steel_demand_forecast.ipynb` — executed analysis
- `app/app.py` — Streamlit dashboard (country/sector selector, forecast fan, logistics)
- `src/build_data.py`, `src/forecast.py`, `src/validate_data.py`
- `outputs/` — `total_forecasts.csv`, `forecasts.csv` (sectoral),
  `metrics.csv`, `driver_correlation.csv`, `headline_numbers.json`

## Limitations

- **Vintage revisions.** worldsteel revises earlier years between
  editions: China 2021 was 952.0 Mt in the April 2022 SRO and 954.4 Mt
  in World Steel in Figures 2026 (+0.25%); 2018-2020 come from older SRO
  vintages. One consistent vintage is used per year and the revision is
  disclosed in `data/SOURCES.md`.
- **Apparent use is not consumption.** It is production + imports −
  exports of finished steel: steel available to an economy, not steel
  actually built into products. It also includes steel later exported
  inside manufactured goods.
- **Sector splits are allocations.** No annual China- or Indonesia-specific
  sectoral demand series is published; the splits are transparent
  allocations from published shares (see Method).
- **Short series.** China has 8 annual points, Indonesia 4. The China
  backtest is only 3 years and the Indonesia "forecast" is a scenario
  model, not a fitted time series. The wide 2030 fan for China
  (650.6-810.2 Mt) is the honest consequence.
- **Correlations are not causation, and n is small.** Driver correlations
  use 7 overlapping years for China (GDP, vehicle production) and 5 for
  real estate investment; Indonesia's are not reported (3 years). The
  property-investment correlation (+0.18) is weak — the construction
  story is in the sustained multi-year decline, not in a tight
  year-to-year correlation.
- **Logistics distances are approximate** route distances, not surveyed
  voyages; transit days assume a Capesize at 13 knots.
