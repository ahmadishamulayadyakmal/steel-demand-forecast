"""Streamlit dashboard: steel demand forecasts for Indonesia and China.

Run from the repo root:  streamlit run app/app.py
Data: data/*.csv (published figures, see data/SOURCES.md).
Forecasts: outputs/*.csv (see src/forecast.py for the method).
"""

import pathlib

import pandas as pd
import streamlit as st

ROOT = pathlib.Path(__file__).resolve().parent.parent

st.set_page_config(page_title="Steel Demand Forecast — Indonesia & China",
                   layout="wide")
st.title("Steel Demand Forecast — Indonesia & China by Sector")
st.markdown(
    "Apparent steel use (finished steel) and sector forecasts to 2030. "
    "China's forecast is shown as a fan of scenarios because no trend model "
    "beats a flat forecast on the 2023-2025 backtest. Indonesia's forecast "
    "is a growth-scenario model from the 2024 base of 18.3 Mt."
)

demand = pd.read_csv(ROOT / "data" / "steel_demand.csv")
sector = pd.read_csv(ROOT / "data" / "sector_demand.csv")
shares = pd.read_csv(ROOT / "data" / "sector_shares.csv")
total_fc = pd.read_csv(ROOT / "outputs" / "total_forecasts.csv")
sector_fc = pd.read_csv(ROOT / "outputs" / "forecasts.csv")
metrics = pd.read_csv(ROOT / "outputs" / "metrics.csv")
routes = pd.read_csv(ROOT / "data" / "logistics_routes.csv")
imports = pd.read_csv(ROOT / "data" / "iron_ore_coal_imports.csv")
corr = pd.read_csv(ROOT / "outputs" / "driver_correlation.csv")

country = st.selectbox("Country", ["China", "Indonesia"])

hist = demand[demand["country"] == country].sort_values("year")
latest = hist.iloc[-1]
c1, c2, c3 = st.columns(3)
c1.metric("Latest demand", f"{latest['demand_mt']:.1f} Mt",
          f"year {int(latest['year'])}")
if country == "China":
    c2.metric("Change 2021-2025", "-16.6%",
              "954.4 → 796.0 Mt")
    c3.metric("2030 fan (Holt - linear)", "650.6 - 810.2 Mt",
              "wide uncertainty")
else:
    c2.metric("CAGR 2021-2024", "+5.8%", "15.46 → 18.3 Mt")
    c3.metric("2030 base scenario", "24.5 Mt", "range 22.5 - 26.7 Mt")

st.subheader("History and forecast")
fc = total_fc[total_fc["country"] == country]
chart = fc.pivot(index="year", columns="scenario",
                 values="total_demand_mt")
hist_series = hist.set_index("year")["demand_mt"].rename("history")
chart = pd.concat([hist_series, chart], axis=1)
st.line_chart(chart)
st.dataframe(fc, hide_index=True)

st.subheader("Sector breakdown")
if country == "China":
    scen = st.selectbox("China forecast scenario",
                        ["holt_trend", "linear_trend", "naive_flat",
                         "sro_anchor"])
else:
    scen = st.selectbox("Indonesia forecast scenario",
                        ["base", "low", "high"])
sfc = sector_fc[(sector_fc["country"] == country)
                & (sector_fc["scenario"] == scen)]
st.bar_chart(sfc.pivot(index="year", columns="sector",
                       values="demand_mt"))
st.dataframe(sfc, hide_index=True)
st.markdown(
    "**Sector shares are labelled allocations, not reported sectoral "
    "demand.** China: worldsteel global end-use split 2025. Indonesia: "
    "construction 78% (IISIA); the rest allocated by worldsteel global "
    "non-construction proportions."
)

st.subheader("Backtest (China, 2023-2025) and validation (Indonesia)")
st.dataframe(metrics, hide_index=True)
st.markdown(
    "China: the naive flat forecast (MAPE 9.0%) beats Holt damped trend "
    "(12.85%) and the linear trend (20.5%) — a structural break, not a "
    "modelling failure. Indonesia: the base scenario implies 19.2 Mt for "
    "2025 against SEAISI's published forecast of 19.6 Mt (1.99% apart)."
)

st.subheader("Drivers")
st.dataframe(corr, hide_index=True)
st.markdown(
    "China's steel demand growth has decoupled from GDP growth "
    "(correlation -0.41) and vehicle production growth (-0.74): the "
    "property/construction cycle drives demand, not the wider economy. "
    "Correlations are only reported with at least 5 overlapping years."
)

st.subheader("Raw-material logistics")
st.markdown(
    "China imported **1,237.8 Mt of iron ore in 2024** (General "
    "Administration of Customs), 62% from Australia and 22% from Brazil "
    "by volume, and **115 Mt of coking coal**, about half overland from "
    "Mongolia."
)
st.dataframe(routes[["commodity", "origin", "destination",
                     "sea_distance_nm", "typical_transit_days_at_13kn",
                     "chokepoints"]], hide_index=True)
st.dataframe(imports[["commodity", "supplier", "supplier_share_pct",
                      "source"]], hide_index=True)
st.markdown(
    "Distances are approximate route distances; transit days assume a "
    "Capesize at 13 knots. The Mongolia coking-coal route is overland "
    "(truck and rail), not seaborne."
)
