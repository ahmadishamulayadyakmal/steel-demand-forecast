"""Regenerate notebooks/01_steel_demand_forecast.ipynb from this script."""

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

CELLS = [
    ("md", "# Steel Demand Forecast — Indonesia & China by Sector\n\n"
     "Apparent steel use (finished steel) for China, 2018-2025, and "
     "Indonesia, 2021-2024, split into four sectors and forecast to 2030. "
     "All data are published figures — see `data/SOURCES.md`. Sector splits "
     "are labelled allocations, not reported sectoral demand."),
    ("code", "import pathlib\nimport numpy as np\nimport pandas as pd\n"
     "import matplotlib.pyplot as plt\nfrom statsmodels.tsa.holtwinters "
     "import ExponentialSmoothing\n\nROOT = pathlib.Path('..').resolve()\n"
     "demand = pd.read_csv(ROOT / 'data' / 'steel_demand.csv')\n"
     "shares = pd.read_csv(ROOT / 'data' / 'sector_shares.csv')\n"
     "sector = pd.read_csv(ROOT / 'data' / 'sector_demand.csv')\n"
     "drivers = pd.read_csv(ROOT / 'data' / 'macro_drivers.csv')\n"
     "demand.head(12)"),
    ("md", "## 1. Demand history: China falls, Indonesia grows\n\n"
     "China's apparent steel use peaked in 2020-2021 and has fallen every "
     "year since; Indonesia's has grown about 5-6% a year."),
    ("code", "pivot = demand.pivot(index='year', columns='country', "
     "values='demand_mt')\nfig, ax = plt.subplots(figsize=(9, 4))\n"
     "pivot.plot(ax=ax, marker='o')\nax.set_ylabel('Apparent steel use (Mt, "
     "finished steel)')\nax.set_title('Apparent steel use: China vs Indonesia')"
     "\nax.grid(alpha=0.3)\nplt.tight_layout()\nplt.show()\n\n"
     "china = pivot['China']\nprint('China 2021-2025 change: '\n"
     "      f\"{(china.loc[2025] / china.loc[2021] - 1) * 100:.1f}%\")\n"
     "idn = pivot['Indonesia'].dropna()\nprint('Indonesia 2021-2024 CAGR: '\n"
     "      f\"{(idn.loc[2024] / idn.loc[2021]) ** (1/3) - 1:.1%}\")"),
    ("md", "## 2. Sector split (labelled allocation)\n\n"
     "China uses the worldsteel global end-use split for 2025. Indonesia "
     "uses the IISIA construction share of 78%; the remaining 22% is "
     "allocated by worldsteel global non-construction proportions. "
     "See `src/build_data.py` for the derivation."),
    ("code", "sector_2025 = sector[(sector['year'] == 2025) | "
     "((sector['country'] == 'Indonesia') & (sector['year'] == 2024))]\n"
     "print(sector_2025.pivot(index='sector', columns='country', "
     "values='demand_mt'))\nprint()\nprint(shares)"),
    ("md", "## 3. China backtest: no trend model beats a flat forecast\n\n"
     "Train 2018-2022, test 2023-2025. The property-driven structural break "
     "makes mechanical trend extrapolation unreliable — the honest finding "
     "is the forecast fan, not a single line."),
    ("code", "y = demand[demand['country'] == 'China'].set_index('year')"
     "['demand_mt']\ntrain, test = y.loc[2018:2022], y.loc[2023:2025]\n"
     "holt = ExponentialSmoothing(train, trend='add', damped_trend=True, "
     "seasonal=None).fit(optimized=True)\npred_holt = holt.forecast(3)\n"
     "pred_naive = np.full(3, train.iloc[-1])\ncoef = np.polyfit("
     "np.arange(5), np.log(train.values), 1)\n"
     "pred_lin = np.exp(np.polyval(coef, np.arange(5, 8)))\n\n"
     "def mape(a, f):\n    return float(np.mean(np.abs((a - f) / a)) * 100)\n\n"
     "for name, pred in [('Holt damped', pred_holt.values), "
     "('Naive', pred_naive), ('Linear (log)', pred_lin)]:\n"
     "    print(f'{name:15s} MAPE {mape(test.values, pred):.2f}%  '\n"
     "          f'RMSE {np.sqrt(np.mean((test.values - pred) ** 2)):.1f} Mt')"),
    ("md", "## 4. Forecast fan to 2030\n\n"
     "China: Holt trend, linear trend, flat naive, and the worldsteel Short "
     "Range Outlook anchor (October 2026: -2.0% in 2026, -1.0% in 2027). Indonesia: "
     "growth scenarios from the 2024 base of 18.3 Mt."),
    ("code", "fc = pd.read_csv(ROOT / 'outputs' / 'total_forecasts.csv')\n"
     "print(fc.pivot_table(index='year', columns=['country', 'scenario'], "
     "values='total_demand_mt'))\n\nfig, axes = plt.subplots(1, 2, figsize=(12, 4))\n"
     "for ax, country in zip(axes, ['China', 'Indonesia']):\n"
     "    sub = fc[fc['country'] == country]\n"
     "    for scen, g in sub.groupby('scenario'):\n"
     "        ax.plot(g['year'], g['total_demand_mt'], marker='o', label=scen)\n"
     "    hist = demand[demand['country'] == country]\n"
     "    ax.plot(hist['year'], hist['demand_mt'], 'k--', label='history')\n"
     "    ax.set_title(country)\n    ax.set_ylabel('Mt')\n    ax.legend(fontsize=8)\n"
     "    ax.grid(alpha=0.3)\nplt.tight_layout()\nplt.show()"),
    ("md", "## 5. Drivers: steel demand has decoupled from GDP and cars\n\n"
     "China's demand growth correlates negatively with GDP growth and with "
     "vehicle-production growth over 2019-2025 — the property/construction "
     "cycle, not the wider economy or autos, drives Chinese steel demand."),
    ("code", "corr = pd.read_csv(ROOT / 'outputs' / 'driver_correlation.csv')\n"
     "print(corr)\nprint()\nprint(drivers[drivers['country'] == 'China']"
     "[['year', 'gdp_growth_pct', 'real_estate_investment_growth_pct', "
     "'vehicle_production_million_units']])"),
    ("md", "## 6. Logistics: the raw-material lifeline\n\n"
     "China imported 1,237.8 Mt of iron ore in 2024 — about 70% of world "
     "imports — 62% from Australia and 22% from Brazil by volume, and "
     "1,258.7 Mt in 2025, a record high. Coking "
     "coal imports were 115 Mt in 2024, about half overland from Mongolia."),
    ("code", "routes = pd.read_csv(ROOT / 'data' / 'logistics_routes.csv')\n"
     "print(routes[['commodity', 'origin', 'destination', 'sea_distance_nm', "
     "'typical_transit_days_at_13kn', 'chokepoints']].to_string(index=False))\n"
     "print()\nprint(pd.read_csv(ROOT / 'data' / 'iron_ore_coal_imports.csv')"
     "[['commodity', 'supplier', 'supplier_share_pct']].to_string(index=False))"),
]


def make_cell(kind, source):
    if kind == "md":
        return {"cell_type": "markdown", "metadata": {},
                "source": source.splitlines(keepends=True)}
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": source.splitlines(keepends=True)}


def main():
    nb = {"cells": [make_cell(k, s) for k, s in CELLS],
          "metadata": {"kernelspec": {"display_name": "Python 3",
                                       "language": "python",
                                       "name": "python3"},
                       "language_info": {"name": "python", "version": "3.12"}},
          "nbformat": 4, "nbformat_minor": 5}
    out = ROOT / "notebooks" / "01_steel_demand_forecast.ipynb"
    out.write_text(json.dumps(nb, indent=1))
    print(f"wrote {out} ({len(CELLS)} cells)")


if __name__ == "__main__":
    main()
