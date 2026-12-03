"""Forecast steel demand for China and Indonesia, 2026-2030.

China: Holt damped-trend exponential smoothing (statsmodels), fitted on
apparent steel use 2018-2025. Backtest: fit on 2018-2022, forecast
2023-2025, compared with a naive (last-value) benchmark. The worldsteel
Short Range Outlook (October 2026) anchor - China demand -2.0% in 2026,
-1.0% in 2027 - is shown alongside as an external check, not as an input.

Indonesia: only four realised annual points (2021-2024), too few for a
time-series model, so the forecast is a transparent scenario model:
growth rates applied to the 2024 base of 18.3 Mt. The base rate (5.0%/yr)
is validated against the realised 2021-2024 CAGR and the SEAISI 2025
forecast (+5.5%, 19.6 Mt).

Sector forecasts hold each country's sector shares at their latest
published allocation (see data/sector_shares.csv).
"""

import json
import pathlib

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

FORECAST_YEARS = [2026, 2027, 2028, 2029, 2030]


def mape(actual, forecast):
    actual = np.asarray(actual, dtype=float)
    forecast = np.asarray(forecast, dtype=float)
    return float(np.mean(np.abs((actual - forecast) / actual)) * 100)


def main():
    demand = pd.read_csv(DATA / "steel_demand.csv")
    shares = pd.read_csv(DATA / "sector_shares.csv")
    drivers = pd.read_csv(DATA / "macro_drivers.csv")

    metrics = []

    # ---------------- China: Holt damped trend ----------------
    cn = demand[demand["country"] == "China"].sort_values("year")
    y = cn.set_index("year")["demand_mt"]

    # Backtest: train 2018-2022, test 2023-2025. Three models, same test.
    train = y.loc[2018:2022]
    test = y.loc[2023:2025]
    holt_bt = ExponentialSmoothing(train, trend="add", damped_trend=True,
                                   seasonal=None).fit(optimized=True)
    pred_bt = holt_bt.forecast(len(test))
    naive_bt = np.full(len(test), train.iloc[-1])
    # Linear trend on log demand (OLS).
    x_tr = np.arange(len(train))
    coef = np.polyfit(x_tr, np.log(train.values), 1)
    x_te = np.arange(len(train), len(train) + len(test))
    lin_bt = np.exp(np.polyval(coef, x_te))
    for name, pred in [("Holt damped trend", pred_bt.values),
                       ("Naive (last value)", naive_bt),
                       ("Linear trend (log)", lin_bt)]:
        metrics.append({"country": "China", "model": name,
                        "test_period": "2023-2025",
                        "rmse_mt": float(np.sqrt(
                            np.mean((test.values - pred) ** 2))),
                        "mape_pct": mape(test.values, pred)})

    # Full fits and 2026-2030 forecasts, one per model.
    holt = ExponentialSmoothing(y, trend="add", damped_trend=True,
                                seasonal=None).fit(optimized=True)
    cn_fc = {"holt_trend": pd.Series(holt.forecast(len(FORECAST_YEARS)).values,
                                      index=FORECAST_YEARS)}
    x_all = np.arange(len(y))
    coef_all = np.polyfit(x_all, np.log(y.values), 1)
    x_fut = np.arange(len(y), len(y) + len(FORECAST_YEARS))
    cn_fc["linear_trend"] = pd.Series(np.exp(np.polyval(coef_all, x_fut)),
                                      index=FORECAST_YEARS)
    cn_fc["naive_flat"] = pd.Series(np.full(len(FORECAST_YEARS), y.iloc[-1]),
                                    index=FORECAST_YEARS)
    # worldsteel SRO October 2026 anchor: China -2.0% in 2026, -1.0% in
    # 2027 (revised down from the April 2026 SRO: -1.5% in 2026, flat in
    # 2027). External published forecast, shown alongside - not a model
    # output. 2026 = 796.0 * 0.98; 2027 = 780.1 * 0.99.
    cn_fc["sro_anchor"] = pd.Series(
        [round(float(y.loc[2025]) * 0.98, 1),
         round(float(y.loc[2025]) * 0.98 * 0.99, 1)],
        index=[2026, 2027])

    # ---------------- Indonesia: scenario growth ----------------
    idn = demand[demand["country"] == "Indonesia"].sort_values("year")
    base_2024 = float(idn[idn["year"] == 2024]["demand_mt"].iloc[0])
    cagr_21_24 = (base_2024 / float(idn[idn["year"] == 2021]["demand_mt"]
                                    .iloc[0])) ** (1 / 3) - 1
    scenarios = {"low": 0.035, "base": 0.050, "high": 0.065}
    idn_fc = {name: [round(base_2024 * (1 + g) ** (yr - 2024), 2)
                     for yr in FORECAST_YEARS]
              for name, g in scenarios.items()}
    # Validation: base scenario (5.0%/yr from the 2024 base) implies
    # 19.2 Mt for 2025; SEAISI's published 2025 forecast was 19.6 Mt.
    seaisi_2025 = 19.6
    base_2025 = round(base_2024 * 1.05, 2)
    metrics.append({"country": "Indonesia",
                    "model": "Scenario growth (base 5.0%/yr)",
                    "test_period": "2025 forecast vs SEAISI 19.6 Mt",
                    "rmse_mt": round(abs(base_2025 - seaisi_2025), 2),
                    "mape_pct": round(
                        abs(base_2025 - seaisi_2025) / seaisi_2025 * 100, 2)})

    # ---------------- Driver correlations (growth vs growth) ---
    # Only growth rates are correlated (levels would be spurious), and a
    # correlation is only reported with n >= 5 overlapping years.
    cn_d = drivers[drivers["country"] == "China"].copy()
    cn_d = cn_d.merge(y.rename("demand_mt").reset_index(), on="year",
                      how="inner")
    cn_d["demand_growth"] = cn_d["demand_mt"].pct_change() * 100
    cn_d["vehicle_production_growth"] = cn_d[
        "vehicle_production_million_units"].pct_change() * 100
    corr_rows = []
    for col in ["gdp_growth_pct", "real_estate_investment_growth_pct",
                "vehicle_production_growth"]:
        sub = cn_d[["demand_growth", col]].dropna()
        corr_rows.append({
            "country": "China", "driver": col,
            "correlation_with_demand_growth": round(
                float(sub["demand_growth"].corr(sub[col])), 3)
            if len(sub) >= 5 else None,
            "n_years": len(sub),
            "note": "" if len(sub) >= 5 else "too few years to interpret"})
    id_d = drivers[drivers["country"] == "Indonesia"].copy()
    id_d = id_d.merge(idn[["year", "demand_mt"]], on="year", how="inner")
    id_d["demand_growth"] = id_d["demand_mt"].pct_change() * 100
    sub = id_d[["demand_growth", "gdp_growth_pct"]].dropna()
    corr_rows.append({"country": "Indonesia", "driver": "gdp_growth_pct",
                      "correlation_with_demand_growth": None,
                      "n_years": len(sub),
                      "note": "too few years to interpret"})
    pd.DataFrame(corr_rows).to_csv(OUT / "driver_correlation.csv", index=False)

    # ---------------- Assemble forecasts ----------------
    rows = []
    for scen, series in cn_fc.items():
        for yr, val in series.items():
            rows.append({"country": "China", "year": yr, "scenario": scen,
                         "total_demand_mt": round(float(val), 1)})
    for name, vals in idn_fc.items():
        for yr, val in zip(FORECAST_YEARS, vals):
            rows.append({"country": "Indonesia", "year": yr,
                         "scenario": name, "total_demand_mt": val})
    total_fc = pd.DataFrame(rows)

    sector_rows = []
    for _, r in total_fc.iterrows():
        for _, s in shares[shares["country"] == r["country"]].iterrows():
            sector_rows.append({
                "country": r["country"], "year": int(r["year"]),
                "scenario": r["scenario"], "sector": s["sector"],
                "share_pct": s["share_pct"],
                "demand_mt": round(r["total_demand_mt"] * s["share_pct"] / 100, 2),
            })
    sector_fc = pd.DataFrame(sector_rows)
    total_fc.to_csv(OUT / "total_forecasts.csv", index=False)
    sector_fc.to_csv(OUT / "forecasts.csv", index=False)
    pd.DataFrame(metrics).to_csv(OUT / "metrics.csv", index=False)

    best = min(metrics[:3], key=lambda m: m["mape_pct"])
    headline = {
        "china_2025_mt": float(y.loc[2025]),
        "china_2021_mt": float(y.loc[2021]),
        "china_change_2021_2025_pct": round(
            float((y.loc[2025] / y.loc[2021] - 1) * 100), 1),
        "china_holt_forecast_2030_mt": round(
            float(cn_fc["holt_trend"].loc[2030]), 1),
        "china_holt_forecast_2026_mt": round(
            float(cn_fc["holt_trend"].loc[2026]), 1),
        "china_linear_forecast_2030_mt": round(
            float(cn_fc["linear_trend"].loc[2030]), 1),
        "china_sro_2026_mt": round(float(cn_fc["sro_anchor"].loc[2026]), 1),
        "china_sro_2027_mt": round(float(cn_fc["sro_anchor"].loc[2027]), 1),
        "china_backtest_holt_mape_pct": round(metrics[0]["mape_pct"], 2),
        "china_backtest_naive_mape_pct": round(metrics[1]["mape_pct"], 2),
        "china_backtest_linear_mape_pct": round(metrics[2]["mape_pct"], 2),
        "china_best_backtest_model": best["model"],
        "indonesia_2021_mt": float(idn[idn["year"] == 2021]["demand_mt"].iloc[0]),
        "indonesia_2024_mt": base_2024,
        "indonesia_cagr_2021_2024_pct": round(float(cagr_21_24 * 100), 1),
        "indonesia_forecast_2030_base_mt": idn_fc["base"][-1],
        "indonesia_forecast_2030_low_mt": idn_fc["low"][-1],
        "indonesia_forecast_2030_high_mt": idn_fc["high"][-1],
        "indonesia_seaisi_2025_forecast_mt": seaisi_2025,
        "indonesia_base_2025_implied_mt": base_2025,
    }
    (OUT / "headline_numbers.json").write_text(json.dumps(headline, indent=2))
    print(json.dumps(headline, indent=2))
    print(metrics)


if __name__ == "__main__":
    main()
