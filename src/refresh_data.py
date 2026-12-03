"""Monthly data-refresh check for this repo.

What it does
------------
1. Prints the vintages currently in data/ (so a human can see what the
   repo is standing on).
2. Lightly checks whether the known source pages answer: a HEAD
   request to each canonical source URL. A page that answers is NOT
   proof of a new edition -- it only tells the reviewer the publisher
   is reachable; the reviewer still has to read the page and confirm
   the edition, year and figures before touching any CSV. A failed
   request is reported, never fatal.
3. Re-runs the full local pipeline (build_data -> forecast ->
   validate_data) so the shipped CSVs and outputs always match the
   code in src/.

What it never does: download or transcribe data by itself, invent a
figure, or push anything. New numbers are transcribed by a human from
the published source into data/raw/, with the source, URL and access
date recorded in data/SOURCES.md (see docs/REFRESH.md).

Run from the repo root, monthly (see docs/REFRESH.md):

    python src/refresh_data.py

Exit code is 0 when the pipeline passes; non-zero only when the local
build/forecast/validate pipeline itself fails.
"""

import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

SOURCES = [
    ("worldsteel Short Range Outlook (latest edition)",
     "https://worldsteel.org/media/press-releases/2026/worldsteel-short-range-outlook-october-2026/"),
    ("World Steel in Figures (latest edition)",
     "https://worldsteel.org/data/world-steel-in-figures/world-steel-in-figures-2026/"),
    ("NBS China — real estate investment (latest release)",
     "https://www.stats.gov.cn/english/PressRelease/"),
    ("BPS Statistics Indonesia — GDP (latest release)",
     "https://www.bps.go.id/en/pressrelease"),
    ("SEAISI — ASEAN steel demand",
     "https://www.seaisi.org/"),
]

NOT_YET_PUBLISHED = [
    "World Steel in Figures 2027 (expected June 2027)",
    "worldsteel Short Range Outlook April 2027 (expected April 2027)",
    "Indonesia 2025 realised apparent steel consumption on the "
    "IISIA/SEAISI series (secondary reports conflict: 19.3 vs 20.4 Mt)",
]


def show_vintages():
    import pandas as pd

    demand = pd.read_csv(DATA / "steel_demand.csv")
    drivers = pd.read_csv(DATA / "macro_drivers.csv")
    imports = pd.read_csv(DATA / "iron_ore_coal_imports.csv")
    print("Current vintages in data/:")
    for country in ("China", "Indonesia"):
        sub = demand[demand["country"] == country]
        print(f"  Steel demand {country}: {int(sub['year'].min())}-"
              f"{int(sub['year'].max())} "
              f"(latest: {sub.iloc[-1]['demand_mt']} Mt in "
              f"{int(sub.iloc[-1]['year'])})")
    for country in ("China", "Indonesia"):
        sub = drivers[drivers["country"] == country]
        print(f"  Macro drivers {country}: {int(sub['year'].min())}-"
              f"{int(sub['year'].max())}")
    print(f"  Iron ore / coking coal imports: "
          f"{', '.join(str(int(y)) for y in sorted(imports['year'].unique()))}")


def check_sources():
    print("\nSource reachability (a 200 only means the page answers -- "
          "read it to confirm the edition):")
    for label, url in SOURCES:
        try:
            req = urllib.request.Request(url, method="HEAD",
                                         headers={"User-Agent": "Muse-refresh-check/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                print(f"  OK   {resp.status}  {label}")
        except Exception as exc:  # noqa: BLE001 -- reported, not fatal
            print(f"  SKIP {label}: {exc.__class__.__name__} (check manually)")
    print("\nNot yet published / not verified -- do not invent figures from these:")
    for item in NOT_YET_PUBLISHED:
        print(f"  - {item}")


def run_pipeline():
    print("\nRe-running the local pipeline:")
    steps = [
        [sys.executable, "src/build_data.py"],
        [sys.executable, "src/forecast.py"],
        [sys.executable, "src/validate_data.py"],
    ]
    for cmd in steps:
        print(f"  $ {' '.join(cmd)}")
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True,
                                text=True)
        print(result.stdout, end="")
        if result.returncode != 0:
            print(result.stderr, end="")
            print(f"FAILED: {' '.join(cmd)}")
            return 1
    print("Pipeline passed.")
    return 0


def main():
    show_vintages()
    check_sources()
    return run_pipeline()


if __name__ == "__main__":
    raise SystemExit(main())
