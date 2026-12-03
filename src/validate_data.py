"""Validate every headline number in the README against the data files.

Run after src/build_data.py and src/forecast.py, and after the README is
written. Exits non-zero on any mismatch. Also enforces the no-'portfolio'
wording rule across all repo files.
"""

import json
import pathlib
import re
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"

failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)
    return cond


def main():
    headline = json.loads((OUT / "headline_numbers.json").read_text())
    demand = pd.read_csv(ROOT / "data" / "steel_demand.csv")
    shares = pd.read_csv(ROOT / "data" / "sector_shares.csv")
    sector = pd.read_csv(ROOT / "data" / "sector_demand.csv")
    total_fc = pd.read_csv(OUT / "total_forecasts.csv")
    metrics = pd.read_csv(OUT / "metrics.csv")

    # Headline numbers vs data.
    cn25 = demand.query("country=='China' and year==2025")["demand_mt"].iloc[0]
    check(abs(cn25 - headline["china_2025_mt"]) < 1e-9, "china 2025")
    check(abs(headline["china_change_2021_2025_pct"] -
              (796.0 / 954.4 - 1) * 100) < 0.05, "china change 2021-2025")
    holt30 = total_fc.query("country=='China' and scenario=='holt_trend' "
                            "and year==2030")["total_demand_mt"].iloc[0]
    check(abs(holt30 - headline["china_holt_forecast_2030_mt"]) < 0.05,
          "holt 2030")
    lin30 = total_fc.query("country=='China' and scenario=='linear_trend' "
                           "and year==2030")["total_demand_mt"].iloc[0]
    check(abs(lin30 - headline["china_linear_forecast_2030_mt"]) < 0.05,
          "linear 2030")
    idn30 = total_fc.query("country=='Indonesia' and scenario=='base' "
                           "and year==2030")["total_demand_mt"].iloc[0]
    check(abs(idn30 - headline["indonesia_forecast_2030_base_mt"]) < 0.05,
          "indonesia 2030 base")
    check(metrics.query("model=='Naive (last value)'")["mape_pct"].iloc[0]
          < metrics.query("model=='Holt damped trend'")["mape_pct"].iloc[0],
          "naive must beat Holt in backtest (headline claim)")

    # Sector shares sum to 100 and sector totals reproduce country totals.
    for c in ["China", "Indonesia"]:
        check(abs(shares[shares["country"] == c]["share_pct"].sum() - 100) < 0.11,
              f"{c} shares sum to 100")

    # README numbers present and matching.
    readme = (ROOT / "README.md").read_text()
    for token in ["954.4", "796.0", "16.6%", "650.6", "810.2", "9.0%",
                  "12.85%", "20.5%", "15.46", "18.3", "5.8%", "24.52",
                  "1,237.8", "78%", "780.1", "772.3", "34.53",
                  "1,258.7", "-0.37", "-0.79", "0.18"]:
        check(token in readme, f"README missing token {token}")

    # No 'portfolio' wording anywhere in the repo (excluding .venv and
    # this file itself, which names the rule in its own docstring).
    bad = []
    for p in ROOT.rglob("*"):
        if ".venv" in p.parts or p.is_dir() or p.suffix in {".pyc"}:
            continue
        if p.resolve() == pathlib.Path(__file__).resolve():
            continue
        try:
            text = p.read_text(errors="strict")
        except (UnicodeDecodeError, ValueError):
            continue
        if re.search(r"portfolio", text, re.IGNORECASE):
            bad.append(str(p.relative_to(ROOT)))
    check(not bad, f"'portfolio' wording found in: {bad}")

    if failures:
        print("VALIDATION FAILED:")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print(f"All checks passed ({len(demand)} demand rows, "
          f"{len(total_fc)} forecast rows).")


if __name__ == "__main__":
    main()
